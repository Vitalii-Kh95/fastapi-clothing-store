class AuthError(Exception):
    """Base exception for auth domain"""

    pass


class InvalidCredentialsError(AuthError):
    """Raised when email|phone/password combination is invalid"""

    pass


class UserAlreadyExistsError(AuthError):
    """Raised when attempting to create a user with an email that already exists"""

    pass


# -------------------- Order/Checkout ---------------
class OrderError(Exception):
    """Base exception for order/checkout domain."""

    pass


class InvalidOrderStateError(OrderError):
    """Operation not allowed in current order state."""

    pass


class StockConflictError(OrderError):
    """Optimistic lock failure during stock decrement."""

    pass
