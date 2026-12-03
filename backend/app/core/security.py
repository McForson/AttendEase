
from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError

from app.core.config import settings


password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )



def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key,
        algorithm="HS256"
    )

    return encoded_jwt



def decode_access_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"]
        )

        if not payload.get("sub"):
            return None

        return payload

    except JWTError:
        return None


#generate a QR token for attendance session
def create_qr_token(session_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(seconds=30)

    payload = {
        "session_id": session_id,
        "type": "attendance_qr",
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )



def verify_qr_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=["HS256"]
        )

        if payload.get("type") != "attendance_qr":
            return None

        session_id = payload.get("session_id")

        if not isinstance(session_id, int):
            return None

        return payload

    except JWTError:
        return None



def create_qr_token(session_id: int, session_expires_at: datetime) -> str:
    now = datetime.now(timezone.utc)

    token_expiry = now + timedelta(seconds=30)

    expire = min(token_expiry, session_expires_at)

    payload = {
        "session_id": session_id,
        "type": "attendance_qr",
        "exp": expire
    }

    return jwt.encode(
        payload,
        settings.secret_key,
        algorithm="HS256"
    )