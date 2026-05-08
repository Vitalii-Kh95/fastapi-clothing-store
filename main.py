# import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app.auth_router import auth_router
# from src.app.checkout_router import checkout_router
from src.app.products_router import products_router

# from src.dummy.routes import dummy_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(lifespan=lifespan)
# app.include_router(dummy_router)
app.include_router(router=auth_router)
# app.include_router(router=checkout_router)
app.include_router(router=products_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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
