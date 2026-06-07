from fastapi import APIRouter, Depends, HTTPException
from jose import jwt, JWTError

from app.core.security import oauth2_scheme
from app.core.config import SECRET_KEY, ALGORITHM

router = APIRouter()


# 🔐 Step 1: Get user from token automatically
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


# 🔐 Step 2: Protected route
@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return {"user": current_user}