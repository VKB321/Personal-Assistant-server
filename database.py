from motor.motor_asyncio import AsyncIOMotorClient

from config import settings

if not settings.MONGO_URL:
    raise RuntimeError("MONGO_DB_URL is not set in .env")

client = AsyncIOMotorClient(settings.MONGO_URL)
db = client[settings.MONGO_DB_NAME]
