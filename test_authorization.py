
from datetime import datetime, timedelta, timezone

import jwt
import authorization
import auth


def create_token(user_id, secret=None, expiry_hours=1):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(hours=expiry_hours)
    }

    return jwt.encode(
        payload,
        secret or auth.JWT_SECRET,
        algorithm=auth.JWT_ALGORITHM
    )


def test_valid_token_returns_user_id():
    token = create_token(1)

    result = authorization.require_authentication(token)

    assert result == 1


def test_missing_token_is_rejected():
    assert authorization.require_authentication(None) is None


def test_malformed_token_is_rejected():
    assert authorization.require_authentication("invalid-token") is None


def test_expired_token_is_rejected():
    token = create_token(1, expiry_hours=-1)

    assert authorization.require_authentication(token) is None


def test_tampered_token_is_rejected():
    token = create_token(
        1,
        secret="incorrect_test_secret_that_is_long_enough"
    )

    assert authorization.require_authentication(token) is None


def test_user_can_access_own_records():
    token = create_token(1)

    assert authorization.authorize_user(token, 1) is True


def test_user_cannot_access_another_users_records():
    token = create_token(1)

    assert authorization.authorize_user(token, 2) is False


def test_invalid_token_cannot_access_records():
    assert authorization.authorize_user(None, 1) is False
