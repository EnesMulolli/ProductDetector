from fastapi import APIRouter, HTTPException
from db.db import create_user, get_user_by_email
import hashlib
from auth.schemas import LoginRequest,RegisterRequest

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register")
def register(request: RegisterRequest):
    existing_user = get_user_by_email(request.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = hashlib.sha256(request.password.encode()).hexdigest()
    create_user(request.name, request.email, hashed_password)
    return {"message": "User registered successfully!"}

@router.post("/login")
def login(request: LoginRequest):
    user = get_user_by_email(request.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    hashed_password = hashlib.sha256(request.password.encode()).hexdigest()
    if user["password"] != hashed_password:
        raise HTTPException(status_code=400, detail="Incorrect password")
    return {
        "message": "Login successful!",
        "user_id": user['id'],
        "name": user['name'],
        "role": user['role']
    }