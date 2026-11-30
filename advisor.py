
import os
import json
import time
import httpx

from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from auth import get_current_user


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

router = APIRouter(prefix="/api/advisor")

MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://127.0.0.1:11434"
).rstrip("/")

KNOWLEDGE_PATH = BASE_DIR / "game_knowledge.json"

active_users = set()
last_requests = {}


def load_game_knowledge():
    with open(
        KNOWLEDGE_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


def build_system_prompt():
    knowledge = load_game_knowledge()

    knowledge_text = json.dumps(
        knowledge,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return f"""
You are NEXUS AI, the official virtual game advisor
for Synchro-Strike Nexus.

You specialize in this fictional strategy game.

GAME KNOWLEDGE:

{knowledge_text}

YOUR RESPONSIBILITIES:

- Explain game mechanics.
- Recommend fictional character classes.
- Compare classes.
- Explain strengths and weaknesses.
- Suggest balanced team compositions.
- Help beginners understand the game.
- Explain proposed maps and game modes.
- Explain website features.
- Explain cosmetic items and activation keys.

YOUR RULES:

- Always answer in the user's language.
- Use the provided game knowledge.
- Be friendly, concise and informative.
- Explain why you recommend something.
- Do not invent confirmed game statistics.
- Do not invent implemented abilities.
- Clearly identify proposed features as concepts.
- Keep recommendations within fictional gameplay.
- Keep responses appropriate for teenage players.
- Do not provide dangerous real-world instructions.
- Never request passwords or payment information.
- Never claim access to private player accounts.
- Never claim that you can modify purchases.
- PayPal Sandbox does not process real money.
- If information is missing, say so.
- Avoid unnecessary introductions.
- Do not repeat the user's question.
- Prefer short answers and clear paragraphs.
"""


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
async def advisor_chat(
    request: AdvisorRequest,
    user=Depends(get_current_user)
):
    user_id = user["id"]

    if request.messages[-1].role != "user":
        raise HTTPException(
            status_code=400,
            detail="Invalid conversation"
        )

    now = time.monotonic()

    if (
        active_users
        or now - last_requests.get(user_id, -100) < 3
    ):
        raise HTTPException(
            status_code=429,
            detail="Please wait before sending another message"
        )

    active_users.add(user_id)
    last_requests[user_id] = now

    try:
        try:
            system_prompt = build_system_prompt()

        except (OSError, ValueError):
            raise HTTPException(
                status_code=500,
                detail="Game knowledge file is unavailable"
            )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        messages.extend(
            message.model_dump()
            for message in request.messages[-6:]
        )

        async with httpx.AsyncClient(
            timeout=180
        ) as client:

            response = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": MODEL,
                    "messages": messages,
                    "stream": False,
                    "keep_alive": 0,
                    "options": {
                        "temperature": 0.4,
                        "num_predict": 300,
                        "num_ctx": 4096,
                        "num_thread": 2
                    }
                }
            )

            response.raise_for_status()

            data = response.json()

        answer = data["message"]["content"].strip()

        if not answer:
            raise HTTPException(
                status_code=502,
                detail="Empty AI response"
            )

        return {
            "reply": answer,
            "advisor": "NEXUS AI"
        }

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="Ollama is not running"
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI response timed out"
        )

    except (httpx.HTTPError, KeyError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="AI service unavailable"
        )

    finally:
        active_users.discard(user_id)
