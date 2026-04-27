# import uuid

from fastapi import APIRouter, HTTPException

from src.utils.stripe import stripe

# from ..services.order import OrderService
# from .schemas import CartSubmission, CartValidationResult, OrderStatusResponse

checkout_router = APIRouter(prefix="/checkout", tags=["checkout"])

# order_service = OrderService()


@checkout_router.post("/checkout")
async def create_checkout_session():
    """Create a Stripe Checkout Session and return the hosted page URL.

    Stripe Checkout handles the entire payment UI — card form, validation,
    3D Secure, Apple/Google Pay, etc.  The customer is redirected to
    success_url or cancel_url after the flow completes.
    """
    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[
            # Mock item — defined inline via price_data (no pre-created Stripe Price needed)
            {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": 2500,  # $25.00  (amount is in cents)
                    "product_data": {
                        "name": "Cool T-Shirt",
                        "description": "A very cool t-shirt",
                    },
                },
                "quantity": 2,
            },
            # Service fee
            {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": 500,  # $5.00
                    "product_data": {
                        "name": "Service Fee",
                    },
                },
                "quantity": 1,
            },
        ],
        # Stripe redirects the browser here — these are frontend routes, not backend
        success_url="http://localhost:5173/checkout/success?session_id={CHECKOUT_SESSION_ID}",
        cancel_url="http://localhost:5173/checkout-page",
    )

    return {"checkout_url": session.url, "session_id": session.id}


@checkout_router.get("/success")
async def checkout_success(session_id: str):
    """Landing page after successful payment."""
    session = stripe.checkout.Session.retrieve(session_id)
    return {
        "message": "Payment successful!",
        "payment_status": session.payment_status,
        "customer_email": session.customer_details.email
        if session.customer_details
        else None,
    }


@checkout_router.get("/cancel")
async def checkout_cancel():
    return {"message": "Payment cancelled."}


# @checkout_router.post("/cart", response_model=CartValidationResult)
# async def submit_cart(cart: CartSubmission) -> CartValidationResult:
#     """Validate cart: check stock availability and price actuality.

#     Returns cart_approved if everything is valid, or rejected with a list of issues.
#     """
#     return await order_service.submit_cart(cart)


# @checkout_router.get("/orders/{order_id}", response_model=OrderStatusResponse)
# async def get_order(order_id: uuid.UUID) -> OrderStatusResponse:
#     """Get current order status."""
#     result = await order_service.get_order(order_id)
#     if not result:
#         raise HTTPException(status_code=404, detail="Order not found")
#     return result
