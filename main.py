# import os
from contextlib import asynccontextmanager

# import stripe
from fastapi import FastAPI

from src.auth.app.router import auth_router
from src.database import create_db_and_tables
from src.shop.routers.products import products_router

# from src.dummy.routes import dummy_router

# stripe.api_key = os.environ["STRIPE_SECRET_KEY"]


# def fetch_payment_link():
#     payment_link = stripe.PaymentLink.create(
#         line_items=[{"price": "price_1MxGxjKJv2x7Sx6Z", "quantity": 1}]
#     )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # on startup
    await create_db_and_tables()
    yield
    # here we can write smth that should be run on shutdown


app = FastAPI(lifespan=lifespan)
# app.include_router(dummy_router)
app.include_router(router=auth_router)
app.include_router(products_router)


# @app.post("/create-checkout-session")
# def create_checkout_session():
#     session = stripe.checkout.Session.create(
#         mode="subscription",
#         payment_method_types=["card"],
#         line_items=[
#             {
#                 "price": "price_12345",  # Stripe Price ID
#                 "quantity": 1,
#             }
#         ],
#         success_url="http://localhost:8000/success",
#         cancel_url="http://localhost:8000/cancel",
#     )
#     return {"checkout_url": session.url}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
