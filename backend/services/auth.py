import base64
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta

from sqlmodel import Session

from ..config import get_settings
from ..models import AuthSession, User

PASSWORD_ITERATIONS = 600_000
PASSWORD_ALGORITHM = "pbkdf2_sha256"


def normalize_email(email: str) -> str:
    return email.strip().lower()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return "$".join((
        PASSWORD_ALGORITHM,
        str(PASSWORD_ITERATIONS),
        base64.urlsafe_b64encode(salt).decode("ascii"),
        base64.urlsafe_b64encode(digest).decode("ascii"),
    ))


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = stored_hash.split("$", 3)
        if algorithm != PASSWORD_ALGORITHM:
            return False
        iterations = int(iterations_text)
        if iterations < 100_000 or iterations > 1_000_000:
            return False
        salt = base64.urlsafe_b64decode(salt_text.encode("ascii"))
        expected = base64.urlsafe_b64decode(digest_text.encode("ascii"))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_auth_session(
    db: Session,
    user: User | None,
    is_demo: bool = False,
) -> tuple[AuthSession, str]:
    settings = get_settings()
    token = secrets.token_urlsafe(32)
    duration = (
        timedelta(hours=settings.DEMO_SESSION_HOURS)
        if is_demo
        else timedelta(days=settings.AUTH_SESSION_DAYS)
    )
    auth_session = AuthSession(
        id=str(uuid.uuid4()),
        token_hash=hash_token(token),
        user_id=user.id if user else None,
        is_demo=is_demo,
        expires_at=datetime.utcnow() + duration,
    )
    db.add(auth_session)
    db.commit()
    db.refresh(auth_session)
    return auth_session, token


