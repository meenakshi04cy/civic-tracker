import psycopg
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app.auth.security import check_password, current_user, hasher, make_token
from app.db import get_conn

router = APIRouter(tags=["auth"])


class RegisterIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=254)
    password: str = Field(min_length=10, max_length=128)
    is_adult: bool
    consent: bool


@router.post("/auth/register", status_code=201)
def register(data: RegisterIn, conn=Depends(get_conn)):
    if not (data.is_adult and data.consent):
        raise HTTPException(400, "You must be 18 or older and give consent")
    try:
        return conn.execute(
            """INSERT INTO users (email, password_hash) VALUES (%s, %s)
               RETURNING id, email, role""",
            (data.email.lower(), hasher.hash(data.password)),
        ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "Email already registered")


@router.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends(), conn=Depends(get_conn)):
    user = conn.execute(
        "SELECT id, password_hash FROM users WHERE email = %s",
        (form.username.lower(),),
    ).fetchone()
    if user is None or not check_password(user["password_hash"], form.password):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": make_token(user["id"]), "token_type": "bearer"}


@router.delete("/me", status_code=204)
def delete_me(user=Depends(current_user), conn=Depends(get_conn)):
    # Unpublished reports (and their media rows) go with the account
    conn.execute(
        "DELETE FROM issues WHERE reporter_id = %s AND status IN ('pending','rejected')",
        (user["id"],),
    )
    conn.execute("DELETE FROM users WHERE id = %s", (user["id"],))