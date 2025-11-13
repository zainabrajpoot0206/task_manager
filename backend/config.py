from dotenv import load_dotenv
import os

# Load variables from .env
load_dotenv()

# MongoDB URI
MONGO_URI = os.getenv("MONGO_URI")

# JWT Secret
JWT_SECRET = os.getenv("JWT_SECRET")

# Email settings
EMAIL_HOST = os.getenv("EMAIL_HOST")
EMAIL_PORT = int(os.getenv("EMAIL_PORT", 587))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
