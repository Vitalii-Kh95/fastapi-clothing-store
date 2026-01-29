import pytest
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from src.app.schemas import UserProfileCreate


async def test_can_create_user(client):
    user_data = UserProfileCreate(
        email="a@b.com", password="password1A", given_name="John", surname="Doe"
    )
    response = client.post("/auth/signup", json=user_data.model_dump())
    assert response.status_code == 201
    assert response.json()["email"] == user_data.email
    assert response.json()["given_name"] == user_data.given_name
    assert response.json()["surname"] == user_data.surname


# from src.dependencies import get_session


# @pytest.fixture(name="session")
# def session_fixture():
#     engine = create_engine(
#         "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
#     )
#     SQLModel.metadata.create_all(engine)
#     with Session(engine) as session:
#         yield session


# @pytest.fixture(name="client")
# def client_fixture(session: Session):
#     def get_session_override():
#         return session

#     app.dependency_overrides[get_session] = get_session_override

#     client = TestClient(app)
#     yield client
#     app.dependency_overrides.clear()
