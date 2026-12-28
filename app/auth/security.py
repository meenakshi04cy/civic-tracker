import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.db import get_conn

SECRET = os.environ["SECRET_KEY"]
hasher = PasswordHasher()
bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")


def check_password(hashed: str, password: str) -> bool:
    try:
        return hasher.verify(hashed, password)
    except VerificationError:
        return False


def make_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=2)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET, algorithm="HS256")


def current_user(token: str = Depends(bearer), conn=Depends(get_conn)):
    try:
        user_id = int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Log in again")
    user = conn.execute(
        "SELECT id, email, role FROM users WHERE id = %s", (user_id,)
    ).fetchone()
    if user is None:
        raise HTTPException(401, "Account not found")
    return user


def moderator(user=Depends(current_user)):
    if user["role"] != "moderator":
        raise HTTPException(403, "Moderators only")
    return user