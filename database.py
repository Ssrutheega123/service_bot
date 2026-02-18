import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

client = AsyncIOMotorClient(MONGO_URI)
db = client.service_bot_db
chats_collection = db.conversations

async def save_message(thread_id, role, content, classification=None):
    """Saves a single message to the MongoDB thread."""
    await chats_collection.update_one(
        {"thread_id": thread_id},
        {
            "$push": {
                "messages": {
                    "role": role,
                    "content": content,
                    "classification": classification,
                    "timestamp": "datetime.utcnow()"
                }
            }
        },
        upsert=True
    )

async def get_chat_history(thread_id):
    """Retrieves all messages for a specific thread."""
    doc = await chats_collection.find_one({"thread_id": thread_id})
    return doc["messages"] if doc else []