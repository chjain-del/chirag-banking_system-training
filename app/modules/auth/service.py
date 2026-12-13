
import hmac
import secrets
import hashlib
from datetime import datetime, timezone

from jose import JWTError, jwt 
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.modules.users.model import User
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    generate_otp,
    hash_otp,
    hash_reset_token,
    hash_password
)

from app.core.config import settings
from app.database.redis import redis_client
from app.core.security import hash_password
from app.core.email import send_otp_email

def login_user(db: Session, email: str, password: str):

    email = email.lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    if not user.is_active:
        return None

    token_data = {
        "sub": str(user.id),
        "role": user.role
    }

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


def logout_user(access_token: str, refresh_token: str) -> bool:

    # 1. Verify both tokens
    try:
        access_payload = jwt.decode(
            access_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        refresh_payload = jwt.decode(
            refresh_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

    except JWTError:
        return False

    # 2. Check token types
    if access_payload.get("type") != "access":
        return False

    if refresh_payload.get("type") != "refresh":
        return False

    # 3. Check both tokens belong to same user
    if access_payload.get("sub") != refresh_payload.get("sub"):
        return False

    # 4. Check required token information
    for payload in (access_payload, refresh_payload):

        if not payload.get("jti") or not payload.get("exp"):
            return False

        remaining = int(
            payload["exp"] -
            datetime.now(timezone.utc).timestamp()
        )

        if remaining <= 0:
            return False

    # 5. Add both tokens to Redis blocklist
    try:
        pipeline = redis_client.pipeline(transaction=True)

        for payload in (access_payload, refresh_payload):

            remaining = int(
                payload["exp"] -
                datetime.now(timezone.utc).timestamp()
            )

            pipeline.setex(
                f"blocklist:{payload['jti']}",
                remaining,
                "true"
            )

        pipeline.execute()

    except Exception:
        raise

    return True


def refresh_user_token(db: Session, refresh_token: str):

    try:
        payload = jwt.decode(
            refresh_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

    except JWTError:
        return None

    if payload.get("type") != "refresh":
        return None

    user_id = payload.get("sub")
    jti = payload.get("jti")

    if not user_id or not jti:
        return None

    # Check whether refresh token is already revoked
    if redis_client.exists(f"blocklist:{jti}"):
        return None

    try:
        user = db.get(User, int(user_id))
    except (ValueError, TypeError):
        return None

    if user is None or not user.is_active:
        return None

    # Generate new tokens
    token_data = {
        "sub": str(user.id),
        "role": user.role
    }

    new_access_token = create_access_token(token_data)
    new_refresh_token = create_refresh_token(token_data)

    # Revoke old refresh token
    remaining_seconds = int(
        payload["exp"] - datetime.now(timezone.utc).timestamp()
    )

    if remaining_seconds <= 0:
        return None

    redis_client.setex(
        f"blocklist:{jti}",
        remaining_seconds,
        "true"
    )

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


# def reset_user_password(
#     db: Session,
#     token: str,
#     new_password: str
# ) -> bool:

#     # 1. Raw token ka hash banao
#     token_hash = hashlib.sha256(
#         token.encode()
#     ).hexdigest()

#     redis_key = f"password_reset:{token_hash}"

#     # 2. Redis se token ko read karke consume karo
#     user_id = redis_client.getdel(redis_key)

#     if user_id is None:
#         return False

#     # 3. User ko database se find karo
#     try:
#         user = db.get(User, int(user_id))
#     except (ValueError, TypeError):
#         return False

#     if user is None or not user.is_active:
#         return False

#     # 4. New password hash karo
#     user.hashed_password = hash_password(new_password)

#     # 5. Database mein save karo
#     try:
#         db.commit()
#         db.refresh(user)

#     except Exception:
#         db.rollback()
#         raise

#     return True




# def create_password_reset_token(user_id: int) -> str:

#     # Secure random token generate karo
#     token = secrets.token_urlsafe(32)

#     # Token ka hash Redis mein store karo
#     token_hash = hashlib.sha256(
#         token.encode()
#     ).hexdigest()

#     redis_client.setex(
#         f"password_reset:{token_hash}",
#         900,  # 15 minutes
#         str(user_id)
#     )

#     # Raw token email ke through user ko bhejna hai
#     return token

def forgot_password(db: Session, email: str):

    email = email.lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    # Same generic response for unknown and known emails
    if not user:
        return

    otp = generate_otp()

    otp_key = f"forgot_password:otp:{email}"
    request_key = f"forgot_password:request:{email}"

    # Prevent repeated OTP requests within 60 seconds
    allowed = redis_client.set(
        request_key,
        "1",
        ex=60,
        nx=True
    )

    if not allowed:
        return

    # Store OTP hash and attempt count for 5 minutes
    redis_client.hset(
        otp_key,
        mapping={
            "otp_hash": hash_otp(otp),
            "attempts": 0
        }
    )

    redis_client.expire(otp_key, 300)

    # Development/testing only
    # print(f"Password reset OTP for {email}: {otp}")
    send_otp_email(email, otp)


def verify_password_otp(email: str, otp: str):

    email = email.lower()

    otp_key = f"forgot_password:otp:{email}"

    stored_data = redis_client.hgetall(otp_key)

    if not stored_data:
        return None

    attempts = int(stored_data.get("attempts", 0))

    if attempts >= 5:
        redis_client.delete(otp_key)
        return None

    stored_hash = stored_data.get("otp_hash")

    if not hmac.compare_digest(stored_hash, hash_otp(otp)):

        attempts = redis_client.hincrby(
            otp_key,
            "attempts",
            1
        )

        if attempts >= 5:
            redis_client.delete(otp_key)

        return None

    # OTP correct: create a temporary reset token
    reset_token = secrets.token_urlsafe(32)

    reset_key = (
        f"forgot_password:reset:{hash_reset_token(reset_token)}"
    )

    pipeline = redis_client.pipeline(transaction=True)

    pipeline.delete(otp_key)
    pipeline.set(
        reset_key,
        email,
        ex=600
    )

    pipeline.execute()

    return reset_token 


def reset_password(
    db: Session,
    reset_token: str,
    new_password: str
):

    reset_key = (
        f"forgot_password:reset:{hash_reset_token(reset_token)}"
    )

    email = redis_client.get(reset_key)

    if not email:
        return False

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user:
        redis_client.delete(reset_key)
        return False

    user.hashed_password = hash_password(new_password)

    try:
        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise

    # Reset token can be used only once
    redis_client.delete(reset_key)

    return True

def change_user_password(
    db: Session,
    user: User,
    old_password: str,
    new_password: str
):

    # 1. Verify old password
    if not verify_password(old_password, user.hashed_password):
        return False

    # 2. Hash new password
    user.hashed_password = hash_password(new_password)

    # 3. Save new password
    try:
        db.commit()
        db.refresh(user)

    except Exception:
        db.rollback()
        raise

    return True