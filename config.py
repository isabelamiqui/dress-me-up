import os

from dotenv import load_dotenv

# Used to read values from .env file.
load_dotenv()

class Config:
    # Uses Supabase URL, but defaults to local SQLite database if not found.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///wardrobe.db")
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")