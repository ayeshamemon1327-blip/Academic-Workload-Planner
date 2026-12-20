
import sqlite3
import pytest
import jwt

import auth


# Separate test key with sufficient length for HS256
INVALID_TEST_SECRET = "incorrect_test_secret_at_least_32_bytes_long"


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "auth_test.db"

    def get_test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(auth, "get_connection", get_test_connection)

    connection = get_test_connection()

    connection.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    return get_test_connection


def create_test_user():
    return auth.register_user(
        "test_user",
        "test@example.com",
        "password123"
    )


def test_correct_credentials_login_successfully(test_db):
    success, message = create_test_user()
    assert success is True

    result = auth.login_user("test_user", "password123")

    assert result is not None
    assert result["username"] == "test_user"
    assert "token" in result


def test_incorrect_password_is_rejected(test_db):
    create_test_user()

    result = auth.login_user("test_user", "wrongpassword")

    assert result is None


def test_nonexistent_user_is_rejected(test_db):
    result = auth.login_user("unknown_user", "password123")

    assert result is None


def test_password_is_stored_as_hash(test_db):
    create_test_user()

    connection = test_db()
    user = connection.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        ("test_user",)
    ).fetchone()
    connection.close()

    password_hash = user["password_hash"]

    assert password_hash != "password123"
    assert auth.bcrypt.checkpw(
        b"password123",
        password_hash.encode("utf-8")
    )


def test_jwt_contains_required_claims(test_db):
    create_test_user()

    result = auth.login_user("test_user", "password123")

    payload = jwt.decode(
        result["token"],
        auth.JWT_SECRET,
        algorithms=[auth.JWT_ALGORITHM]
    )

    assert payload["sub"] == str(result["user_id"])
    assert "iat" in payload
    assert "exp" in payload
    assert payload["exp"] > payload["iat"]


def test_missing_and_malformed_tokens_are_rejected():
    assert auth.validate_token(None) is None
    assert auth.validate_token("") is None
    assert auth.validate_token("not-a-valid-token") is None


def test_expired_token_is_rejected():
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "iat": now - timedelta(hours=3),
        "exp": now - timedelta(hours=1)
    }

    expired_token = jwt.encode(
        payload,
        auth.JWT_SECRET,
        algorithm=auth.JWT_ALGORITHM
    )

    assert auth.validate_token(expired_token) is None


def test_invalid_signature_is_rejected():
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "iat": now,
        "exp": now + timedelta(hours=1)
    }

    invalid_token = jwt.encode(
        payload,
        INVALID_TEST_SECRET,
        algorithm=auth.JWT_ALGORITHM
    )

    assert auth.validate_token(invalid_token) is None
