# import uuid

# from fastapi import APIRouter, HTTPException

# from ..services.order import OrderService
# from .schemas import CartSubmission, CartValidationResult, OrderStatusResponse

# checkout_router = APIRouter(prefix="/checkout", tags=["checkout"])

# order_service = OrderService()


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
