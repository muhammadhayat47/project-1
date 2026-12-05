"""Password hashing and JWT session tokens."""
from datetime import datetime, timedelta, timezone

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import db_models

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)

# bcrypt only looks at the first 72 bytes of a password. bcrypt >= 5.0 raises an
# error for longer input (and passlib 1.7.4 trips over that while self-testing,
# which made every register/login request fail with a 500). So we call bcrypt
# directly and truncate to 72 bytes ourselves, consistently for hash + verify.
# Hashes created earlier by passlib are standard "$2b$..." bcrypt hashes, so
# existing accounts keep working.
_BCRYPT_MAX_BYTES = 72


def _to_bytes(password: str) -> bytes:
    return password.encode("utf-8")[:_BCRYPT_MAX_BYTES]


class _BcryptContext:
    """Tiny stand-in for passlib's CryptContext (same .hash / .verify names)."""

    def hash(self, secret: str) -> str:
        return bcrypt.hashpw(_to_bytes(secret), bcrypt.gensalt()).decode("utf-8")

    def verify(self, secret: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(_to_bytes(secret), hashed.encode("utf-8"))
        except (ValueError, TypeError):
            return False


pwd_context = _BcryptContext()


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


async def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> db_models.User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        raise credentials_error
    email = decode_token(token)
    if not email:
        raise credentials_error
    user = db.query(db_models.User).filter(db_models.User.email == email).first()
    if not user:
        raise credentials_error
    return user


async def get_current_user_optional(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> db_models.User | None:
    if not token:
        return None
    email = decode_token(token)
    if not email:
        return None
    return db.query(db_models.User).filter(db_models.User.email == email).first()
