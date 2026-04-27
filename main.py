# import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app.auth_router import auth_router
from src.app.checkout_router import checkout_router
from src.app.products_router import products_router
from src.database import DEFAULT_SESSION_FACTORY, create_db_and_tables
from src.models.orders import OrderStatus

# from src.dummy.routes import dummy_router

# def fetch_payment_link():
#     payment_link = stripe.PaymentLink.create(
#         line_items=[{"price": "price_1MxGxjKJv2x7Sx6Z", "quantity": 1}]
#     )


async def seed_order_statuses() -> None:
    """Seed OrderStatus rows if they don't exist."""
    from sqlmodel import select

    status_names = ["cart_approved", "rejected"]
    async with DEFAULT_SESSION_FACTORY() as session:
        for name in status_names:
            stmt = select(OrderStatus).where(OrderStatus.name == name)
            result = await session.exec(stmt)
            if not result.one_or_none():
                session.add(OrderStatus(name=name))
        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # on startup
    await create_db_and_tables()
    await seed_order_statuses()
    yield
    # here we can write smth that should be run on shutdown


app = FastAPI(lifespan=lifespan)
# app.include_router(dummy_router)
app.include_router(router=auth_router)
app.include_router(router=checkout_router)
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
