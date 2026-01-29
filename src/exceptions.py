class AuthError(Exception):
    """Base exception for auth domain"""

    pass


class InvalidCredentialsError(AuthError):
    """Raised when email/password combination is invalid"""

    pass


class UserAlreadyExistsError(AuthError):
    """Raised when attempting to create a user with an email that already exists"""

    pass
