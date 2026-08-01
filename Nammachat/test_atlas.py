import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.database.config import settings

async def check_connection():
    print(f"Connecting to MongoDB Atlas at: {settings.MONGODB_URL[:45]}...")
    client = AsyncIOMotorClient(settings.MONGODB_URL, serverSelectionTimeoutMS=5000)
    db = client[settings.DATABASE_NAME]
    try:
        # Ping server
        await client.admin.command('ping')
        print("[OK] MongoDB Atlas Ping Succeeded!")
        
        # Test collection check
        cols = await db.list_collection_names()
        print(f"[OK] Database '{settings.DATABASE_NAME}' active. Collections: {cols}")
    except Exception as e:
        print(f"[WARN] Atlas connection attempt error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(check_connection())
