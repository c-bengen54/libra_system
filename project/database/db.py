from pathlib import Path
from dotenv import load_dotenv
import os
import psycopg

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set")


def _connect():
    return psycopg.connect(DATABASE_URL, connect_timeout=10)


def _execute(query, params=None):
    with _connect() as conn:
        conn.execute(query, params)


def _fetch_all(query, params=None):
    with _connect() as conn:
        return conn.execute(query, params).fetchall()


def _fetch_one(query, params=None):
    with _connect() as conn:
        return conn.execute(query, params).fetchone()