from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from backend.models.user import PyObjectId

# MongoDB Notification model
class NotificationModel(BaseModel):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    task_id: PyObjectId        # Linked task
    user_id: PyObjectId        # Employee who receives it
    message: str
    sent: bool = False          # Has email been sent?
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# Pydantic schemas
class NotificationCreate(BaseModel):
    task_id: str
    user_id: str
    message: str

class NotificationResponse(BaseModel):
    id: str
    task_id: str
    user_id: str
    message: str
    sent: bool
    created_at: datetime
