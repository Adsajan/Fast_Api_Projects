from fastapi import FastAPI
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.server_api import ServerApi

from app.core.config import DB_NAME, MONGODB_URI, TODO_COLLECTION


async def connect_to_mongo(app: FastAPI) -> None:
    # Create the async client once and store it on app.state.
    # ServerApi("1") opts into the stable MongoDB API version.
    client = AsyncIOMotorClient(MONGODB_URI, server_api=ServerApi("1"))
    app.state.mongo_client = client
    app.state.mongo_db = client[DB_NAME]
    app.state.todos_collection = app.state.mongo_db[TODO_COLLECTION]

    # Validate that the connection works at startup.
    await client.admin.command("ping")


async def close_mongo_connection(app: FastAPI) -> None:
    # Gracefully close the async client on shutdown.
    client = getattr(app.state, "mongo_client", None)
    if client is not None:
        client.close()
