# import os
from contextlib import asynccontextmanager

# import stripe
from fastapi import FastAPI

from src.database import create_db_and_tables
from src.auth.routes import auth_router

# stripe.api_key = os.environ["STRIPE_SECRET_KEY"]


# def fetch_payment_link():
#     payment_link = stripe.PaymentLink.create(
#         line_items=[{"price": "price_1MxGxjKJv2x7Sx6Z", "quantity": 1}]
#     )


# GET / subscription
# POST / subscription / cancel
# GET / subscriptions / me
# POST /subscriptions/{sub_id}/cancel	Cancel subscription	Your backend calls stripe.subscriptions.update(..., cancel_at_period_end=True).
# POST /subscriptions/{sub_id}/resume
# POST /checkout-session


@asynccontextmanager
async def lifespan(app: FastAPI):
    # on startup
    create_db_and_tables()
    yield
    # here we can write smth that should be run on shutdown


app = FastAPI(lifespan=lifespan)
# app.include_router(products.router)
# app.include_router(prices.router)
app.include_router(router=auth_router)
# app.include_router(subscriptions.router)


# @app.put("/sku")
# async def update_subscription(sku_id: int): ...
# @app.delete("/sku")
# async def delete_subscription(sku_id: int): ...
# @app.get("/sku/")
# async def get_subscription_detail_by_client_id(client_id: int): ...
# @app.post("/sku/purchase")
# async def purchase_subscription(sku: int): ...
# @app.post("/sku/cancel")
# async def cancel_subscription(sku: int): ...
# @app.post("/sku/refund")
# async def refund_subscription(sku: int): ...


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
