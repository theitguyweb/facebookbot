from passlib.context import CryptContext
from fastapi import HTTPException
from starlette.responses import RedirectResponse
from .database import get_db
from .models import User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def find_user_by_email(db, email: str):
    return db.query(User).filter(User.email == email).first()

def create_user(db, name: str, email: str, password: str, role: str) -> User:
    existing = find_user_by_email(db, email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    u = User(name=name, email=email, password_hash=get_password_hash(password), role=role)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

def require_login(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login")
    return None

def current_user(db, request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.get(User, user_id)