from motor.motor_asyncio import AsyncIOMotorClient
import os 
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_DB_URL")

client = AsyncIOMotorClient(MONGO_URL)

# db = client.personal_ai_agent
db = client.personal_ai