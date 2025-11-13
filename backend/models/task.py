from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId
from backend.models.user import PyObjectId

# MongoDB Task model
class TaskModel(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    title: str
    description: str
    assigned_to: PyObjectId  # Employee user ID
    assigned_by: PyObjectId  # Admin user ID
    status: str = "Pending"  # Pending, In Progress, Completed
    priority: str = "Medium"  # Low, Medium, High
    due_date: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Pydantic schemas for request/response
class TaskCreate(BaseModel):
    title: str
    description: str
    assigned_to: str  # Employee ID
    priority: Optional[str] = "Medium"
    due_date: datetime

class TaskUpdate(BaseModel):
    status: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None

class TaskResponse(BaseModel):
    id: str
    title: str
    description: str
    assigned_to: str
    assigned_by: str
    status: str
    priority: str
    due_date: datetime
    created_at: datetime
    updated_at: datetime
