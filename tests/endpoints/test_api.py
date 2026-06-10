# I switched to creating user using phone number
# from src.app.schemas import UserProfileCreate
# async def test_can_create_user(client):
#     user_data = UserProfileCreate(
#         email="a@b.com",
#         phone_number="+380501111111",
#         password="password1A",
#         full_name="John Doe",
#     )
#     response = await client.post("/auth/signup", json=user_data.model_dump())
#     assert response.status_code == 201
#     assert response.json()["email"] == user_data.email
#     assert response.json()["phone_number"] == user_data.phone_number
#     assert response.json()["full_name"] == user_data.full_name

# async def test_duplicate_user_returns_403(client):
#     user_data = UserProfileCreate(
#         email="dup@test.com",
#         phone_number="+380502222222",
#         password="password1A",
#         full_name="Jane Doe",
#     )
#     response = await client.post("/auth/signup", json=user_data.model_dump())
#     assert response.status_code == 201

#     response = await client.post("/auth/signup", json=user_data.model_dump())
#     assert response.status_code == 403


# async def test_list_users_returns_created_user(client):
#     user_data = UserProfileCreate(
#         email="list@test.com",
#         phone_number="+380503333333",
#         password="password1A",
#         full_name="Bob Smith",
#     )
#     await client.post("/auth/signup", json=user_data.model_dump())

#     response = await client.get("/auth/users")
#     assert response.status_code == 200
#     emails = [u["email"] for u in response.json()]
#     assert "list@test.com" in emails


# async def test_data_does_not_persist_across_tests(client):
#     """Users created in previous tests should not exist here."""
#     response = await client.get("/auth/users")
#     assert response.status_code == 200
#     assert response.json() == []
