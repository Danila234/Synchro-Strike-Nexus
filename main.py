from ml.predictor import router as ml_router
from ai.advisor import router as advisor_router
from payments import router as payments_router
from store import router as store_router
import sqlite3

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware

from database import init_db, get_connection
from schemas import RegisterRequest, LoginRequest

from auth import (
    hash_password,
    verify_password,
    create_token,
    get_current_user
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Synchro-Strike Nexus API",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "Synchro-Strike Nexus API",
        "status": "online"
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/register", status_code=201)
def register(data: RegisterRequest):

    username = data.username.strip()
    email = data.email.lower()

    if len(username) < 3:
        raise HTTPException(
            status_code=400,
            detail="Username is too short"
        )

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (
                username,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
            """,
            (
                username,
                email,
                hash_password(data.password)
            )
        )

        user_id = cursor.lastrowid

        connection.commit()

        return {
            "message": "Account created",
            "access_token": create_token(user_id),
            "token_type": "bearer"
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists"
        )

    finally:
        connection.close()


@app.post("/api/login")
def login(data: LoginRequest):

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (data.email.lower(),)
        ).fetchone()

    finally:
        connection.close()

    if user is None or not verify_password(
        data.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "access_token": create_token(user["id"]),
        "token_type": "bearer"
    }


@app.get("/api/profile")
def profile(user=Depends(get_current_user)):

    connection = get_connection()

    try:
        purchases = connection.execute(
            """
            SELECT
                product_name,
                price_cents,
                activation_key,
                created_at
            FROM purchases
            WHERE user_id = ?
            """,
            (user["id"],)
        ).fetchall()

        return {
            "user": user,
            "purchases": [
                dict(purchase)
                for purchase in purchases
            ]
        }

    finally:
        connection.close()
app.include_router(store_router)
app.include_router(payments_router)
app.include_router(advisor_router)
app.include_router(ml_router)