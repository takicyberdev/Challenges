import sqlite3
import secrets
import hashlib
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "store.db")

PLAYER_EMAIL = "zoro@takicyberdev.com"
PLAYER_PASSWORD = "inma"
ADMIN_EMAIL = "admin@takicyberdev.com"

SWORDS = [
    {
        "name": "Wado Ichimonji",
        "wielder": "Roronoa Zoro",
        "description": "A white-hilted katana passed down to Zoro by his late friend Kuina. "
                        "It is the only one of his three swords not bought or stolen.",
        "price": 950000,
        "image": "wado.svg",
    },
    {
        "name": "Sandai Kitetsu",
        "wielder": "Roronoa Zoro",
        "description": "One of the twelve cursed Kitetsu blades, said to thirst for the blood "
                        "of its own wielder. Zoro won it in a shady auction house.",
        "price": 770000,
        "image": "kitetsu.svg",
    },
    {
        "name": "Enma",
        "wielder": "Roronoa Zoro",
        "description": "A legendary black blade once owned by Kozuki Oden, lent to Zoro so he "
                        "could cut through what ordinary steel cannot.",
        "price": 1500000,
        "image": "enma.svg",
    },
    {
        "name": "Yoru",
        "wielder": "Dracule Mihawk",
        "description": "The largest known black blade, a sword as tall as its owner and "
                        "widely considered the strongest sword in the world.",
        "price": 2000000,
        "image": "yoru.svg",
    },
    {
        "name": "Zangetsu",
        "wielder": "Ichigo Kurosaki",
        "description": "A towering zanpakuto whose sealed form belies the strength of the "
                        "spirit bound within it.",
        "price": 1200000,
        "image": "zangetsu.svg",
    },
]


def hash_password(password: str) -> str:
    salt = "taki_ctf_static_salt"  # fine for a CTF lab, not for production
    return hashlib.sha256((salt + password).encode()).hexdigest()


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(flag: str):
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)  # fresh state every start, as planned

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            token TEXT UNIQUE NOT NULL,
            expires_at TEXT NOT NULL,
            used INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE mails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE swords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            wielder TEXT NOT NULL,
            description TEXT NOT NULL,
            price INTEGER NOT NULL,
            image TEXT NOT NULL
        )
    """)

    # Seed swords
    for s in SWORDS:
        cur.execute(
            "INSERT INTO swords (name, wielder, description, price, image) VALUES (?, ?, ?, ?, ?)",
            (s["name"], s["wielder"], s["description"], s["price"], s["image"]),
        )

    # Seed the player account (credentials are given out — no registration flow)
    cur.execute(
        "INSERT INTO users (email, password_hash, is_admin) VALUES (?, ?, 0)",
        (PLAYER_EMAIL, hash_password(PLAYER_PASSWORD)),
    )

    # Seed the admin account with a password nobody is ever shown
    admin_password = secrets.token_urlsafe(32)
    cur.execute(
        "INSERT INTO users (email, password_hash, is_admin) VALUES (?, ?, 1)",
        (ADMIN_EMAIL, hash_password(admin_password)),
    )

    conn.commit()
    conn.close()


def find_user_by_email(email: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row


def find_user_by_id(user_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def create_reset_token(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires_at = (datetime.utcnow() + timedelta(minutes=15)).isoformat()
    conn = get_conn()
    conn.execute(
        "INSERT INTO reset_tokens (user_id, token, expires_at, used) VALUES (?, ?, ?, 0)",
        (user_id, token, expires_at),
    )
    conn.commit()
    conn.close()
    return token


def get_valid_reset_token(token: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM reset_tokens WHERE token = ? AND used = 0", (token,)
    ).fetchone()
    conn.close()
    if row is None:
        return None
    if datetime.fromisoformat(row["expires_at"]) < datetime.utcnow():
        return None
    return row


def consume_reset_token(token_id: int):
    conn = get_conn()
    conn.execute("UPDATE reset_tokens SET used = 1 WHERE id = ?", (token_id,))
    conn.commit()
    conn.close()


def update_password(user_id: int, new_password: str):
    conn = get_conn()
    conn.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (hash_password(new_password), user_id),
    )
    conn.commit()
    conn.close()


def send_mail(recipient: str, subject: str, body: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO mails (recipient, subject, body, created_at) VALUES (?, ?, ?, ?)",
        (recipient, subject, body, datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()


def get_mails_for(recipient: str):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM mails WHERE recipient = ? ORDER BY id DESC", (recipient,)
    ).fetchall()
    conn.close()
    return rows


def get_all_swords():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM swords ORDER BY id").fetchall()
    conn.close()
    return rows


def get_sword(sword_id: int):
    conn = get_conn()
    row = conn.execute("SELECT * FROM swords WHERE id = ?", (sword_id,)).fetchone()
    conn.close()
    return row
