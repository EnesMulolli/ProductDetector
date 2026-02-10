from fastapi import Depends,HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from db.db import get_user_by_email
import hashlib

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme)):
    user = get_user_by_email(token)
    if not user:
        raise HTTPException(status_code=404, detail="Invalid authentication credentials")
    return user

