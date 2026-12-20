
import os
import bcrypt
import jwt
import sqlite3
from datetime import datetime, timedelta, timezone

from database import get_connection


# JWT configuration
JWT_SECRET = os.getenv(
    "JWT_SECRET",
    "academic_planner_local_test_secret_change_before_submission"
)

JWT_ALGORITHM = "HS256"
TOKEN_EXPIRY_HOURS = 2


def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (username, email, password_hash)
        )

        connection.commit()
        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "Username or email already exists."

    finally:
        connection.close()


def login_user(username, password):

    connection = get_connection()

    try:
        user = connection.execute(
            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE username = ?
            """,
            (username.strip(),)
        ).fetchone()

    finally:
        connection.close()

    if user is None:
        return None

    password_valid = bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"].encode("utf-8")
    )

    if not password_valid:
        return None

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user["id"]),
        "iat": now,
        "exp": now + timedelta(hours=TOKEN_EXPIRY_HOURS)
    }

    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )

    return {
        "user_id": user["id"],
        "username": user["username"],
        "token": token
    }


def validate_token(token):

    if not token or not isinstance(token, str):
        return None

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
            options={"require": ["sub", "iat", "exp"]}
        )

        return int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
