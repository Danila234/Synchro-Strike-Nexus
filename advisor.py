import os
import time
import httpx

from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from auth import get_current_user

from .rag_engine import get_rag_engine
from .system_prompt import build_system_prompt, localize_response
from .squad_integration import build_prediction_context
from .conversation import prepare_conversation

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

router = APIRouter(
    prefix="/api/advisor",
    tags=["AI Advisor"]
)

active_users = set()
last_requests = {}


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=2000
    )


class AdvisorRequest(BaseModel):
    messages: list[ChatMessage] = Field(
        min_length=1,
        max_length=16
    )


@router.post("/chat")
async def chat(
    request: AdvisorRequest,
    user=Depends(get_current_user)
):
    user_id = user["id"]

    if request.messages[-1].role != "user":
        raise HTTPException(
            status_code=400,
            detail="The last message must be from the user"
        )

    now = time.monotonic()

    if user_id in active_users:
        raise HTTPException(
            status_code=429,
            detail="AI Advisor is processing your request"
        )

    if now - last_requests.get(user_id, -100) < 3:
        raise HTTPException(
            status_code=429,
            detail="Please wait before sending another message"
        )

    active_users.add(user_id)
    last_requests[user_id] = now

    try:
        conversation = prepare_conversation(
            request.messages
        )

        language = conversation["language"]

        rag = await run_in_threadpool(
            get_rag_engine
        )

        knowledge_context = await run_in_threadpool(
            rag.build_context,
            conversation["search_query"],
            language,
            4
        )

        try:
            squad_context = await run_in_threadpool(
                build_prediction_context,
                conversation["prediction_query"],
                language
            )
        except HTTPException:
            squad_context = (
                "Модель подбора отрядов временно недоступна. "
                "Не придумывай результаты."
                if language == "ru"
                else
                "Squad Predictor is temporarily unavailable. "
                "Do not fabricate prediction results."
            )

        system_prompt = build_system_prompt(
            language=language,
            knowledge_context=knowledge_context,
            squad_context=squad_context
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            *conversation["history"]
        ]

        payload = {
            "model": MODEL,
            "messages": messages,
            "stream": False,
            "keep_alive": 0,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
                "repeat_penalty": 1.1,
                "num_predict": 800,
                "num_ctx": 4096,
                "num_thread": 2
            }
        }

        async with httpx.AsyncClient(
            timeout=180.0
        ) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json=payload
            )

            response.raise_for_status()
            data = response.json()

        answer = data["message"]["content"].strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="AI Advisor returned an empty response"
            )

        answer = localize_response(
            answer,
            language
        )

        return {
            "reply": answer,
            "advisor": "NEXUS AI",
            "version": "2.0",
            "language": language
        }

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running"
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI Advisor response timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Failed to communicate with Ollama"
        )

    except (OSError, KeyError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="AI Advisor processing error"
        )

    finally:
        active_users.discard(user_id)


@router.get("/health")
async def health():
    rag = await run_in_threadpool(
        get_rag_engine
    )

    ollama_online = False
    model_available = False

    try:
        async with httpx.AsyncClient(
            timeout=5.0
        ) as client:
            response = await client.get(
                f"{OLLAMA_URL}/api/tags"
            )

            response.raise_for_status()

            models = response.json().get(
                "models",
                []
            )

            ollama_online = True

            model_available = any(
                item.get("name") == MODEL
                for item in models
            )

    except (httpx.HTTPError, ValueError):
        pass

    return {
        "status": (
            "online"
            if ollama_online and model_available
            else "offline"
        ),
        "advisor": "NEXUS AI",
        "version": "2.0",
        "model": MODEL,
        "ollama_online": ollama_online,
        "model_available": model_available,
        "rag_enabled": True,
        "knowledge_documents": rag.get_document_count(),
        "retrieval_method": "TF-IDF + Cosine Similarity",
        "supported_languages": ["ru", "en"],
        "squad_integration_enabled": True,
        "conversation_context": True,
        "response_localization": True
    }