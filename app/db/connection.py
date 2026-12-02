# app/db/connection.py
# Creates the database engine from the DATABASE_URL in .env.

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()


def get_engine():
    """Return a SQLAlchemy engine connected to the database in DATABASE_URL."""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set. Add it to your .env file.")
    return create_engine(url)


def check_connection():
    """Run a trivial query to confirm the database is reachable."""
    with get_engine().connect() as conn:
        return conn.execute(text("SELECT version()")).scalar()