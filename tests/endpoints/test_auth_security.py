# """E2E security tests — HTTP-level attack resilience."""
# from unittest.mock import patch

# valid_code = patch("src.services.auth.check_verification_code", return_value=True)


# async def test_sql_injection_in_phone_does_not_crash(client):
#     """Injection string in phone_number reaches the DB query but SQLAlchemy
#     parameterizes it — must be treated as a literal string, not break the query."""
#     with valid_code:
#         response = await client.post(
#             "/auth/verify-code",
#             json={"phone_number": "' OR 1=1;--", "code": "000000", "full_name": "A"},
#         )
#     assert response.status_code != 500


# async def test_sql_injection_does_not_leak_other_users_session(client):
#     """Injecting another user's phone into the query must not return their tokens.
#     SQLAlchemy parameterization means the injection string is matched literally,
#     so a new unrelated user is created instead of matching the victim."""
#     with valid_code:
#         real = await client.post(
#             "/auth/verify-code",
#             json={"phone_number": "+380501111111", "code": "000000", "full_name": "Real User"},
#         )
#     real_user_id = real.json()["user_id"]

#     with valid_code:
#         attack = await client.post(
#             "/auth/verify-code",
#             json={
#                 "phone_number": "' OR phone_number='+380501111111' --",
#                 "code": "000000",
#                 "full_name": "Attacker",
#             },
#         )

#     assert attack.status_code == 200
#     assert attack.json()["user_id"] != real_user_id
