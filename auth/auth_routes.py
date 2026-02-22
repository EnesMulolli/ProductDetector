from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from db.db import create_user, get_user_by_email
from db.db import get_connection
from auth.schemas import RegisterRequest
from auth.auth_utils import create_access_token
import hashlib

router = APIRouter(prefix="/auth", tags=["auth"])



@router.post("/register")
def register(data: RegisterRequest):

    conn = get_connection()
    cursor = conn.cursor()

    # check existing user
    cursor.execute("SELECT id FROM users WHERE email=?", (data.email,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Email already exists")

    hashed_password = hashlib.sha256(
        data.password.encode()
    ).hexdigest()

    cursor.execute(
        "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
        (data.name, data.email, hashed_password, "user")
    )

    conn.commit()
    conn.close()

    return {"message": "User registered successfully"}



@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 login:
    username = email
    password = password
    """

    user = get_user_by_email(form_data.username)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    hashed_password = hashlib.sha256(
        form_data.password.encode()
    ).hexdigest()

    if user["password"] != hashed_password:
        raise HTTPException(status_code=400, detail="Incorrect password")

    # create JWT token
    token = create_access_token({
        "sub": user["email"],
        "user_id": user["id"],
        "role": user["role"]
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user["role"]
    }