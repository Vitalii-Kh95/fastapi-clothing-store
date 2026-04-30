"""
Fixtures scoped to tests/integration/.

user_service
    A real UserService backed by the test session_factory. Use this to call
    service methods directly without going through HTTP, which is the point
    of integration tests.
    DB cleanup happens automatically because session_factory depends on _cleanup.
"""
import pytest
from src.services.auth import UserService


@pytest.fixture
def user_service(session_factory):
    return UserService(session_factory=session_factory)
