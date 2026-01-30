import pytest
from src.services.auth import UserService


@pytest.fixture(autouse=True)
async def _db_cleanup(_cleanup):
    """Auto-apply DB cleanup for all tests in this package."""
    pass


@pytest.fixture
def user_service(session_factory):
    return UserService(session_factory=session_factory)
