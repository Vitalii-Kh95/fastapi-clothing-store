# from typing import Any

# from fastapi import HTTPException, Request, status
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# from src.auth.utils.blocklist import token_in_blocklist, user_in_blocklist
# from src.auth.utils.jwt import decode_token


# class TokenBearer(HTTPBearer):
#     def __init__(self, auto_error: bool = True):
#         super().__init__(auto_error=auto_error)

#     async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
#         credentials: HTTPAuthorizationCredentials | None = await super().__call__(
#             request
#         )

#         if not credentials:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail="Please provide an access token",
#             )

#         token: str = credentials.credentials

#         if not self.token_valid(token):
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail={
#                     "error": "This token is invalid or expired",
#                     "resolution": "Please get new token",
#                 },
#             )

#         # AM I MESSING UP WITH CONSISTENSY OF MESSAGES SHAPE AGAIN?
#         # I need to come up with a pattern
#         token_data = decode_token(token=token)

#         if token_data and token_in_blocklist(token_data.get("jti", "")):
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail={
#                     "error": "This token is invalid or has been revoked",
#                     "resolution": "Please get new token",
#                 },
#             )

#         # Check user-based blocklist
#         if token_data:
#             user_id = token_data.get("user", {}).get("user_id")
#             iat = token_data.get("iat")

#             if user_id and iat and user_in_blocklist(user_id, int(iat)):
#                 raise HTTPException(
#                     status_code=status.HTTP_403_FORBIDDEN,
#                     detail={
#                         "error": "This token is invalid or has been revoked",
#                         "resolution": "Please get new token",
#                     },
#                 )

#         self.verify_token_data(token_data)

#         return credentials

#     def token_valid(self, token: str) -> bool:
#         token_data = decode_token(token)
#         return True if token_data else False

#     def verify_token_data(self, token_data: Any) -> None:
#         raise NotImplementedError("Please Override this method in child classes")


# class AccessTokenBearer(TokenBearer):
#     def verify_token_data(self, token_data: Any) -> None:
#         if token_data and token_data["refresh"]:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail="Please provide an access token",
#             )


# class RefreshTokenBearer(TokenBearer):
#     def verify_token_data(self, token_data: Any) -> None:
#         if token_data and not token_data["refresh"]:
#             raise HTTPException(
#                 status_code=status.HTTP_403_FORBIDDEN,
#                 detail="Please provide a refresh token",
#             )
