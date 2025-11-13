from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime
from bson import ObjectId

# ---- Shared Validators ----
def _validate_bcrypt_length(value: str) -> str:
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Password must be at most 72 bytes when encoded in UTF-8")
    return value

# Helper class to handle ObjectId with Pydantic
class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

# MongoDB User model
class UserModel(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    username: str
    email: EmailStr
    password_hash: str
    role: str  # "admin" or "employee"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Pydantic schemas for request/response
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str  # Plain password, hash before saving
    role: Optional[str] = None

    @field_validator("password")
    @classmethod
    def ensure_bcrypt_safe_length(cls, value: str) -> str:
        return _validate_bcrypt_length(value)


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def ensure_bcrypt_safe_length(cls, value: str) -> str:
        return _validate_bcrypt_length(value)

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    created_at: datetime
