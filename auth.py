import os
import secrets
import jwt

from pathlib import Path
from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from database import get_connection


KEY_FILE = Path(__file__).resolve().parent / ".jwt_secret"

if not KEY_FILE.exists():
    KEY_FILE.write_text(secrets.token_hex(32))

SECRET_KEY = os.getenv("JWT_SECRET") or KEY_FILE.read_text().strip()

ALGORITHM = "HS256"

password_hasher = PasswordHash.recommended()

security = HTTPBearer(auto_error=False)


def hash_password(password):
    return password_hasher.hash(password)


def verify_password(password, hashed_password):
    return password_hasher.verify(password, hashed_password)


def create_token(user_id):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=24)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, username, email, created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    finally:
        connection.close()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return dict(user)