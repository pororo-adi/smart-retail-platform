import os
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from .database import execute, query

SECRET = os.environ["JWT_SECRET"]
router = APIRouter(prefix="/api")
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/login")
DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt())

class Register(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=255)
    password: str = Field(min_length=8, max_length=72)

@router.post("/register", status_code=201)
def register(body: Register):
    password = body.password.encode()
    if len(password) > 72:
        raise HTTPException(422, "Password is too long")
    hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode()
    try:
        execute("INSERT INTO users (email, password_hash) VALUES (:e, :h)",
                e=body.email.lower(), h=hashed)
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return {"message": "Account created"}

@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    rows = query("SELECT * FROM users WHERE email = :e",
                 e=form.username.lower())
    stored = rows[0]["password_hash"].encode() if rows else DUMMY_HASH
    password = form.password.encode()
    if len(password) > 72 or not bcrypt.checkpw(password, stored) or not rows:
        raise HTTPException(401, "Wrong email or password")
    token = jwt.encode(
        {"sub": str(rows[0]["id"]),
         "exp": datetime.now(timezone.utc) + timedelta(minutes=30)},
        SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}

def current_user(token: str = Depends(oauth2)):
    error = HTTPException(401, "Invalid or expired token",
                          headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = jwt.decode(token, SECRET, algorithms=["HS256"])["sub"]
    except jwt.InvalidTokenError:
        raise error
    rows = query("SELECT id, email, role FROM users WHERE id = :i", i=user_id)
    if not rows:
        raise error
    return rows[0]

def admin_only(user=Depends(current_user)):
    if user["role"] != "admin":
        raise HTTPException(403, "Admin access required")
    return user

@router.get("/me")
def me(user=Depends(current_user)):
    return user

@router.get("/admin/users", dependencies=[Depends(admin_only)])
def list_users():
    return query("SELECT id, email, role, created_at FROM users")