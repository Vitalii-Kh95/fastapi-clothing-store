import redis

from src.settings import settings

# Redis connection for storing blocked/revoked tokens
# Redis is a key-value store - think of it like a dictionary that persists across server restarts
token_blocklist = redis.StrictRedis(
    host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=0, decode_responses=True
)


def revoke_all_tokens_for_user(user_id: str) -> None:
    """
    Invalidate ALL tokens for a user (logout from all devices).

    Use case: When a user wants to log out from ALL devices at once,
    or when you need to force-logout a user for security reasons.

    How it works:
    - Stores the current timestamp under the key "user:{user_id}"
    - Any token with an 'iat' (issued at) time BEFORE this timestamp is considered invalid
    - Tokens issued AFTER this timestamp remain valid

    How it works in Redis:
    - Key: "user:{user_id}" (e.g., "user:abc123")
    - Value: Unix timestamp when logout was triggered
    - Expires after 2 days (172800 seconds) - matches the longest token lifetime

    Args:
        user_id: The unique identifier of the user
    """
    import time

    timestamp = str(int(time.time()))
    token_blocklist.set(f"user:{user_id}", timestamp, ex=172800)


def was_token_issued_before_user_logout(user_id: str, token_issued_at: int) -> bool:
    """
    Check if a token was issued BEFORE the user triggered a "logout all devices" action.

    How it works:
    1. Look up if there's a logout timestamp stored for this user
    2. If no timestamp exists, user never triggered logout-all -> token is valid
    3. If timestamp exists, compare it with the token's issued-at time:
       - Token issued BEFORE logout timestamp -> REVOKED (return True)
       - Token issued AFTER logout timestamp -> VALID (return False)

    Args:
        user_id: The unique identifier of the user
        token_issued_at: The 'iat' (issued at) claim from the JWT - Unix timestamp
                         when the token was created

    Returns:
        True if the token should be rejected (was issued before user logged out everywhere)
        False if the token is still valid
    """
    try:
        result = token_blocklist.get(f"user:{user_id}")

        if result is None:
            return False

        logout_timestamp = int(result)  # type: ignore
        return token_issued_at <= logout_timestamp

    except redis.RedisError:
        # If Redis fails or data is corrupted, fail open (allow token)
        # or fail closed (reject token) depending on your security needs
        return False  # fail open - allows access if Redis is down
    except ValueError:
        return True


# def block_single_token_by_id(token_id: str) -> None:
#     """
#     Block a single JWT token by its unique ID (jti claim).

#     Use case: When a user logs out from ONE device/session, we block just that token.

#     How it works in Redis:
#     - Stores the token_id as a key with empty value
#     - Automatically expires after 1 hour (3600 seconds)
#     - After expiry, the key is automatically deleted from Redis

#     Args:
#         token_id: The 'jti' (JWT ID) claim from the token - a unique identifier for each token
#     """
#     token_blocklist.set(token_id, "", ex=3600)


# def is_single_token_blocked(token_id: str) -> bool:
#     """
#     Check if a specific token has been blocked by its ID.

#     How it works in Redis:
#     - Looks up the token_id as a key
#     - If the key exists, the token was blocked
#     - If the key doesn't exist (returns None), the token is valid

#     Args:
#         token_id: The 'jti' (JWT ID) claim from the token

#     Returns:
#         True if this specific token is blocked, False if it's still valid
#     """
#     result = token_blocklist.get(token_id)
#     return result is not None
