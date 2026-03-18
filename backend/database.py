from motor.motor_asyncio import AsyncIOMotorClient
from config import get_settings

settings = get_settings()

client: AsyncIOMotorClient = None
db = None
using_memory_db = False

async def connect_to_mongo():
    global client, db, using_memory_db
    try:
        client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=2000)
        # Try to ping the server
        await client.admin.command('ping')
        db = client.get_database("chat_app")
        # Create indexes
        try:
            await db.users.create_index("email", unique=True)
            await db.users.create_index("username", unique=True)
            await db.messages.create_index([("timestamp", -1)])
        except Exception:
            pass  # Indexes might already exist
        using_memory_db = False
        print("Connected to MongoDB")
    except Exception as e:
        print(f"MongoDB not available ({e}). Using in-memory database for testing.")
        from memory_db import get_memory_database
        db = get_memory_database()
        using_memory_db = True


async def close_mongo_connection():
    global client
    if client:
        client.close()
        print("Closed MongoDB connection")


def get_database():
    return db
