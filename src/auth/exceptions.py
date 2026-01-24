class AuthError(Exception):
    """Base exception for auth domain"""

    pass


class InvalidCredentialsError(AuthError):
    """Raised when email/password combination is invalid"""

    pass
