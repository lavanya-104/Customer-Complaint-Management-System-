import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Any
import bcrypt
import jwt
from app.core.config import settings

def get_password_hash(password: str) -> str:
    """Hash password using bcrypt (primary) or PBKDF2-HMAC-SHA256 fallback."""
    try:
        pw_bytes = password.encode("utf-8")
        if len(pw_bytes) <= 72:
            salt = bcrypt.gensalt()
            return bcrypt.hashpw(pw_bytes, salt).decode("utf-8")
    except Exception:
        pass

    # PBKDF2 fallback if password > 72 bytes or bcrypt issues
    salt_hex = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_hex.encode("utf-8"),
        100000
    )
    return f"{salt_hex}${key.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password supporting bcrypt ($2b$, $2a$) and PBKDF2 (salt$key) hashes."""
    if not plain_password or not hashed_password:
        return False
        
    try:
        # Check for bcrypt prefix
        if hashed_password.startswith("$2b$") or hashed_password.startswith("$2a$") or hashed_password.startswith("$2y$"):
            pw_bytes = plain_password.encode("utf-8")
            if len(pw_bytes) > 72:
                return False
            return bcrypt.checkpw(pw_bytes, hashed_password.encode("utf-8"))
        
        # Check for PBKDF2 format: salt$key_hex
        if "$" in hashed_password:
            salt_hex, key_hex = hashed_password.split("$", 1)
            new_key = hashlib.pbkdf2_hmac(
                "sha256",
                plain_password.encode("utf-8"),
                salt_hex.encode("utf-8"),
                100000
            )
            return secrets.compare_digest(new_key.hex(), key_hex)
    except Exception:
        return False

    return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create signed JWT access token with UTC expiration."""
    to_encode = data.copy()
    now_utc = datetime.now(timezone.utc)
    if expires_delta:
        expire = now_utc + expires_delta
    else:
        expire = now_utc + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    if isinstance(encoded_jwt, bytes):
        encoded_jwt = encoded_jwt.decode("utf-8")
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """Decode and validate a JWT access token."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except Exception:
        return None
