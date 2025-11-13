from fastapi import Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from bson.errors import InvalidId
from backend.config import MONGO_URI
from backend.utils.auth_utils import oauth2_scheme, verify_jwt

# ---- Database Dependency ----
async def get_db():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client["task_manager"]
    try:
        yield db
    finally:
        client.close()

# ---- Get Current User from JWT ----
async def get_current_user(token: str = Depends(oauth2_scheme), db=Depends(get_db)):
    payload = verify_jwt(token)
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        user_oid = ObjectId(user_id)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await db["users"].find_one({"_id": user_oid})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"id": str(user["_id"]), "username": user["username"], "role": user["role"]}
