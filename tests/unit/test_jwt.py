from datetime import timedelta

import jwt
import pytest

from src.settings import settings
from src.utils.jwt import create_jwt_token, decode_token


@pytest.fixture
def user_data():
    return {"user_id": "abc-123", "email": "test@test.com"}


@pytest.fixture
def access_token(user_data):
    return create_jwt_token(user_data=user_data)


@pytest.fixture
def refresh_token(user_data):
    return create_jwt_token(user_data=user_data, refresh=True, expiry=timedelta(days=2))


def test_valid_token_decodes_successfully(access_token, user_data):
    payload = decode_token(access_token)
    assert payload["user"] == user_data
    assert payload["refresh"] is False
    assert "exp" in payload
    assert "iat" in payload
    assert "jti" in payload


def test_refresh_token_flagged_as_refresh(refresh_token):
    payload = decode_token(refresh_token)
    assert payload["refresh"] is True


def test_unsigned_token_is_rejected(user_data):
    forged = jwt.encode({"user": user_data}, key=None, algorithm="none")
    with pytest.raises(jwt.exceptions.InvalidAlgorithmError):
        decode_token(forged)


def test_token_signed_with_wrong_secret_is_rejected(user_data):
    forged = jwt.encode(
        {"user": user_data}, key="wrong-secret", algorithm=settings.JWT_ALGORITHM
    )
    with pytest.raises(jwt.exceptions.InvalidSignatureError):
        decode_token(forged)


def test_expired_token_is_rejected(user_data):
    expired = create_jwt_token(user_data=user_data, expiry=timedelta(seconds=-1))
    with pytest.raises(jwt.exceptions.ExpiredSignatureError):
        decode_token(expired)


def test_token_with_tampered_payload_is_rejected(access_token):
    # Swap the payload section with a different one
    header, _, signature = access_token.split(".")
    import base64, json

    fake_payload = (
        base64.urlsafe_b64encode(
            json.dumps(
                {"user": {"user_id": "hacker", "email": "h@ck.ed"}, "exp": 9999999999}
            ).encode()
        )
        .rstrip(b"=")
        .decode()
    )
    tampered = f"{header}.{fake_payload}.{signature}"
    with pytest.raises(jwt.exceptions.InvalidSignatureError):
        decode_token(tampered)
