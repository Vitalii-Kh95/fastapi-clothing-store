from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from src.auth.dependencies import AccessTokenBearer
from src.dependencies import get_session

token_bearer = AccessTokenBearer()


dummy_router: APIRouter = APIRouter(
    prefix="", tags=["dummy"], dependencies=[Depends(get_session)]
)


@dummy_router.get(path="/check", status_code=status.HTTP_200_OK)
def check(
    session: Annotated[Session, Depends(get_session)],
    user_details=Depends(token_bearer),
):
    return {"message": "Success!"}
