# from typing import Annotated

# from fastapi import APIRouter, Depends, status
# from sqlmodel import Session

# from src.auth.app.dependencies import AccessTokenBearer, RefreshTokenBearer
# from src.dependencies import get_session

# token_bearer = AccessTokenBearer()
# refresh_token_Bearer = RefreshTokenBearer()

# dummy_router: APIRouter = APIRouter(
#     prefix="", tags=["dummy"], dependencies=[Depends(get_session)]
# )


# @dummy_router.get(path="/check-get", status_code=status.HTTP_200_OK)
# def check(
#     session: Annotated[Session, Depends(get_session)],
#     user_details=Depends(token_bearer),
# ):
#     return {"message": "Success!"}
