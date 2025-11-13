import os
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from dotenv import load_dotenv

# ---- Load environment variables ----
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

async def create_admin():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client["task_manager"]

    # Check if admin already exists
    existing = await db["users"].find_one({"email": ADMIN_EMAIL})
    if existing:
        print("Admin already exists!")
        client.close()
        return

    admin_user = {
        "username": ADMIN_USERNAME,
        "email": ADMIN_EMAIL,
        "password_hash": pwd_context.hash(ADMIN_PASSWORD),
        "role": "admin",
        "created_at": datetime.utcnow()
    }

    result = await db["users"].insert_one(admin_user)
    print(f"Admin created with id: {result.inserted_id}")
    client.close()

# ---- Run script ----
if __name__ == "__main__":
    import asyncio
    asyncio.run(create_admin())
