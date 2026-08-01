import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.database.config import settings

logger = logging.getLogger("nammachat.database")

class Database:
    client: AsyncIOMotorClient = None
    db = None

db = Database()

async def connect_to_mongo():
    logger.info(f"Connecting to MongoDB Atlas at {settings.DATABASE_NAME}...")
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db.db = db.client[settings.DATABASE_NAME]
    
    # Ensure indexes
    try:
        await db.db.users.create_index("username", unique=True)
        await db.db.users.create_index("email", unique=True)
        await db.db.conversations.create_index("conversation_id", unique=True)
        await db.db.messages.create_index([("conversation_id", 1), ("timestamp", 1)])
        logger.info("MongoDB connection established and indexes verified successfully.")
    except Exception as e:
        logger.warning(f"Connected to MongoDB Atlas with index notice: {e}")

async def close_mongo_connection():
    if db.client is not None:
        logger.info("Closing MongoDB connection...")
        db.client.close()
        logger.info("MongoDB connection closed.")

def get_database():
    return db.db
