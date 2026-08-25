import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Verifies the Supabase-issued JWT the frontend attaches as a Bearer token,
    then upserts a shadow row into our own `users` table on first sight —
    Supabase owns signup/login, we just mirror the identity locally."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing bearer token")

    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            audience="authenticated",
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(401, f"Invalid token: {exc}")

    user_id = payload.get("sub")
    email = payload.get("email")
    if not user_id or not email:
        raise HTTPException(401, "Token missing sub/email claim")

    user = db.get(User, user_id)
    if user is None:
        user = User(id=user_id, email=email, name=payload.get("user_metadata", {}).get("name"))
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
