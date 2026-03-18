import os

from dotenv import load_dotenv

# Load environment variables from a local .env file for development.
load_dotenv()

# MongoDB connection string (Atlas or local MongoDB).
MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set. Create a .env file from .env.example.")

# Database and collection names.
DB_NAME = "todo_app"
TODO_COLLECTION = "todos"
