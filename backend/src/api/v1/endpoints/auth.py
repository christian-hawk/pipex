"""
Mock Authentication endpoints for testing.
This is a simple mock auth for development purposes.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime, timedelta
import os
import uuid

router = APIRouter(prefix="/auth", tags=["auth"])

# Mock users for testing (only in development)
MOCK_USERS = {
    "admin@evexia.com": {"password": "admin123", "role": "admin", "name": "Admin User"},
    "user@evexia.com": {"password": "user123", "role": "user", "name": "Test User"},
    "test@evexia.com": {"password": "test123", "role": "user", "name": "Test User"},
}

# Use environment variable or generate a secure random key
# Using uuid for compatibility - in production, use proper secret from env
# WARNING: This is for development only - always use environment variable in production
SECRET_KEY = os.getenv("JWT_SECRET_KEY") or f"dev-secret-{uuid.uuid4().hex}"

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    accessToken: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int = 3600

@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """
    Mock login endpoint for testing.
    
    Available test users:
    - admin@evexia.com / admin123
    - user@evexia.com / user123
    - test@evexia.com / test123
    """
    
    # Check if user exists
    if request.email not in MOCK_USERS:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Check password
    user = MOCK_USERS[request.email]
    if user["password"] != request.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create JWT token
    payload = {
        "email": request.email,
        "role": user["role"],
        "name": user["name"],
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow()
    }
    
    access_token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    refresh_token = jwt.encode(
        {**payload, "exp": datetime.utcnow() + timedelta(days=7)}, 
        SECRET_KEY, 
        algorithm="HS256"
    )
    
    return LoginResponse(
        accessToken=access_token,
        refresh_token=refresh_token,
        expires_in=3600
    )

@router.get("/verify")
async def verify_token(authorization: Optional[str] = None):
    """Verify if a token is valid."""
    if not authorization:
        raise HTTPException(status_code=401, detail="No token provided")
    
    try:
        # Remove "Bearer " prefix if present
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return {"valid": True, "user": payload}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/me")
async def get_current_user(authorization: Optional[str] = None):
    """Get current user information from token."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return {
            "email": payload.get("email"),
            "name": payload.get("name"),
            "role": payload.get("role")
        }
    except:
        raise HTTPException(status_code=401, detail="Invalid token")