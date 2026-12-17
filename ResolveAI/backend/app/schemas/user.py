from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[dict] = None

class TokenData(BaseModel):
    email: Optional[str] = None

class UserLogin(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: Optional[str] = "Administrator"
    department: Optional[str] = "Customer Experience"

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    department: str
    is_active: bool

    class Config:
        from_attributes = True
