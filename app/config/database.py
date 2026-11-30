import os
from urllib.parse import quote_plus

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_ROOT_USERNAME = os.getenv("MONGO_ROOT_USERNAME")
MONGO_ROOT_PASSWORD = os.getenv("MONGO_ROOT_PASSWORD")
MONGO_DATABASE = os.getenv("MONGO_DATABASE")
MONGO_HOST = os.getenv("MONGO_HOST")
MONGO_PORT = int(os.getenv("MONGO_PORT"))

username = quote_plus(MONGO_ROOT_USERNAME or "")
password = quote_plus(MONGO_ROOT_PASSWORD or "")

MONGO_URI = (
    f"mongodb://{username}:{password}"
    f"@{MONGO_HOST}:{MONGO_PORT}/"
    "?authSource=admin"
)

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

database = client[MONGO_DATABASE]


def check_connection():
    try:
        client.admin.command("ping")
        return True
    except Exception as e:
        print(f"MongoDB connection failed: {e}")
        return False