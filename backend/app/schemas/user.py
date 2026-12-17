from datetime import datetime
from typing import Optional, Union, Any
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from app.core.permissions import UserRole

class UserRegisterRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    fullName: Optional[str] = Field(None, min_length=2, max_length=100)
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72, description="Password must be between 6 and 72 characters")

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @property
    def resolved_full_name(self) -> str:
        name = self.full_name or self.fullName or self.name
        if not name or not name.strip():
            raise ValueError("Full name is required.")
        return name.strip()

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=72)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip().lower()
        return v

class UserResponse(BaseModel):
    id: Any
    full_name: str
    fullName: Optional[str] = None
    email: str
    role: Any
    department: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    def model_post_init(self, __context: Any) -> None:
        if not self.fullName:
            self.fullName = self.full_name

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
