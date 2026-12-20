
from auth import validate_token


def require_authentication(token):
    """
    Validate JWT and return the authenticated user ID.
    Return None if the token is invalid or expired.
    """

    user_id = validate_token(token)

    if user_id is None:
        return None

    return user_id


def authorize_user(token, requested_user_id):
    """
    Allow access only when the authenticated user
    matches the requested user.
    """

    authenticated_user_id = require_authentication(token)

    if authenticated_user_id is None:
        return False

    return authenticated_user_id == requested_user_id
