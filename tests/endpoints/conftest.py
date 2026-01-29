import pytest


@pytest.fixture(autouse=True)
async def _db_cleanup(_cleanup):
    """Auto-apply DB cleanup for all tests in this package."""
    pass
