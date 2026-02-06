import pytest
from pydantic import ValidationError

from src.models.auth import UserProfile


def test_user_profile_requires_phone_number():
    """model_validate() should reject a UserProfile missing phone_number.

    Note: SQLModel table models allow direct construction without required fields
    (for ORM loading), but model_validate() enforces Pydantic validation.
    The DB will also enforce NOT NULL.
    """
    with pytest.raises(ValidationError) as exc_info:
        UserProfile.model_validate({"given_name": "John", "surname": "Doe"})

    errors = exc_info.value.errors()
    field_names = [e["loc"][0] for e in errors]
    assert "phone_number" in field_names


def test_user_profile_requires_given_name_and_surname():
    """model_validate() should reject a UserProfile missing name fields."""
    with pytest.raises(ValidationError) as exc_info:
        UserProfile.model_validate({"phone_number": "+380501234567"})

    errors = exc_info.value.errors()
    field_names = [e["loc"][0] for e in errors]
    assert "given_name" in field_names
    assert "surname" in field_names


def test_user_profile_with_required_fields_succeeds():
    """model_validate() with all required fields should work. Email stays optional."""
    user = UserProfile.model_validate(
        {
            "phone_number": "+380501234567",
            "given_name": "John",
            "surname": "Doe",
        }
    )

    assert user.phone_number == "+380501234567"
    assert user.given_name == "John"
    assert user.surname == "Doe"
    assert user.email is None
    assert user.hashed_password == ""
