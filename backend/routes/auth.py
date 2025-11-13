from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from jose import jwt
import bcrypt
from pydantic import EmailStr
from backend.models.user import UserCreate, UserResponse, UserLogin
from backend.config import JWT_SECRET
from motor.motor_asyncio import AsyncIOMotorClient
from backend.dependencies import get_db, get_current_user

router = APIRouter(prefix="/auth", tags=["Auth"])

# ---- Helper functions ----
def hash_password(password: str):
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")

def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_jwt(data: dict, expires_minutes: int = 60):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm="HS256")

# ---- Routes ----
@router.post("/register", response_model=UserResponse)
async def register(user: UserCreate, db: AsyncIOMotorClient = Depends(get_db)):
    role = user.role or "employee"

    # Check if email already exists
    existing = await db["users"].find_one({"email": user.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user_dict = {
        "username": user.username,
        "email": user.email,
        "password_hash": hash_password(user.password),
        "role": role,
        "created_at": datetime.utcnow()
    }

    result = await db["users"].insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    return UserResponse(
        id=str(user_dict["_id"]),
        username=user_dict["username"],
        email=user_dict["email"],
        role=user_dict["role"],
        created_at=user_dict["created_at"]
    )

@router.post("/login")
async def login(data: UserLogin, db: AsyncIOMotorClient = Depends(get_db)):
    user = await db["users"].find_one({"email": data.email})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_jwt({"user_id": str(user["_id"]), "role": user["role"]})
    return {"access_token": token, "token_type": "bearer", "role": user["role"]}


@router.get("/users/email")
async def get_user_by_email(
    value: EmailStr,
    current_user=Depends(get_current_user),
    db: AsyncIOMotorClient = Depends(get_db),
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    user = await db["users"].find_one({"email": value})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "username": user["username"],
        "role": user["role"],
    }
