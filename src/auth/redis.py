import redis

from src.settings import settings

token_blocklist = redis.StrictRedis(
    host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=0, decode_responses=True
)


def add_jti_to_block_list(jti: str) -> None:
    token_blocklist.set(jti, "", ex=3600)


def token_in_blocklist(jti: str) -> bool:
    result = token_blocklist.get(jti)

    return result is not None


def add_user_to_blocklist(user_id: str) -> None:
    """Add user_id to blocklist with current timestamp. All tokens issued before this time will be invalid."""
    import time

    timestamp = str(int(time.time()))
    # Store with expiry matching longest possible token lifetime (2 days for refresh token)
    token_blocklist.set(f"user:{user_id}", timestamp, ex=172800)


def user_in_blocklist(user_id: str, token_issued_at: int) -> bool:
    """Check if user is blocklisted and if token was issued before blocklist time."""
    result = token_blocklist.get(f"user:{user_id}")

    if result is None:
        return False

    blocklist_timestamp = int(result)
    return token_issued_at < blocklist_timestamp
