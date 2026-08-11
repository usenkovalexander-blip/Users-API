import hashlib
import json
import os
import secrets
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any

DATA_DIR = Path(os.getenv("DATA_DIR", "."))
DB_PATH = DATA_DIR / "users.db"
PASSWORDS_PATH = DATA_DIR / "passwords.txt"

_active_users: list[int] = []
_active_users_lock = threading.Lock()
_MAX_ACTIVE_USERS = 5


@contextmanager
def _db_connection():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with _db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                tags TEXT NOT NULL
            )
            """
        )
        conn.commit()


def add_user(name: str, tags: list[str] | None = None) -> int:
    """
    Добавляет пользователя в локальную базу.
    Возвращает id (int).
    """
    user_tags = list(tags) if tags is not None else []
    user_tags.append("new")

    with _db_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, tags) VALUES (?, ?)",
            (name, json.dumps(user_tags)),
        )
        conn.commit()
        row_id = cur.lastrowid
        if row_id is None:
            raise RuntimeError("Failed to insert user")
        return row_id


def _hash_password(password: str, salt: str | None = None) -> str:
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return f"{salt}${digest.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    salt, _ = stored.split("$", 1)
    return secrets.compare_digest(_hash_password(password, salt), stored)


def store_password(user_id: int, password: str) -> None:
    hashed = _hash_password(password)
    with PASSWORDS_PATH.open("a", encoding="utf-8") as f:
        f.write(f"{user_id}:{hashed}\n")


def set_active(user_id: int) -> None:
    with _active_users_lock:
        _active_users.append(user_id)
        if len(_active_users) > _MAX_ACTIVE_USERS:
            _active_users.pop(0)


def get_active_users() -> list[int]:
    with _active_users_lock:
        return list(_active_users)


def get_user_by_name(name: str) -> dict[str, Any] | None:
    with _db_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, tags FROM users WHERE name = ?",
            (name,),
        )
        row = cur.fetchone()

    if not row:
        return None

    uid, uname, tags_json = row
    return {
        "id": uid,
        "name": uname,
        "tags": json.loads(tags_json),
    }
