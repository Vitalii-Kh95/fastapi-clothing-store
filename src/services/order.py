# import uuid
# from datetime import datetime, timezone
# from typing import TYPE_CHECKING

# from sqlmodel import select

# from ..app.schemas import (
#     CartLineItem,
#     CartSubmission,
#     CartValidationResult,
#     CustomerInfo,
#     OrderStatusResponse,
# )
# from ..database import DEFAULT_SESSION_FACTORY
# from ..models.auth import UserProfile
# from ..models.orders import Order, OrderLine, OrderStatus
# from ..models.products import ProductItem
# from .auth import UserService

# if TYPE_CHECKING:
#     from sqlalchemy.ext.asyncio import async_sessionmaker
#     from sqlmodel.ext.asyncio.session import AsyncSession


# class OrderService:
#     def __init__(
#         self,
#         session_factory: "async_sessionmaker[AsyncSession]" = DEFAULT_SESSION_FACTORY,
#     ):
#         self.session_factory = session_factory

#     async def submit_cart(self, cart: CartSubmission) -> CartValidationResult:
#         async with self.session_factory() as session:
#             # 1. Resolve or create customer
#             user = await UserService().resolve_or_create_customer(
#                 session, cart.customer
#             )

#             # 2. Validate each cart line
#             issues: list[str] = []
#             verified_lines: list[CartLineItem] = []
#             total = 0

#             for line in cart.lines:
#                 product_item = await session.get(ProductItem, line.product_item_id)

#                 if not product_item:
#                     issues.append(f"Product item {line.product_item_id} not found")
#                     continue

#                 if product_item.sale_price != line.expected_unit_price:
#                     issues.append(
#                         f"Price changed for SKU {product_item.sku}: "
#                         f"expected {line.expected_unit_price}, "
#                         f"actual {product_item.sale_price}"
#                     )

#                 if product_item.in_stock < line.quantity:
#                     issues.append(
#                         f"Insufficient stock for SKU {product_item.sku}: "
#                         f"requested {line.quantity}, "
#                         f"available {product_item.in_stock}"
#                     )

#                 # Use actual price for the line (snapshot)
#                 actual_price = product_item.sale_price
#                 verified_lines.append(
#                     CartLineItem(
#                         product_item_id=line.product_item_id,
#                         quantity=line.quantity,
#                         expected_unit_price=actual_price,
#                     )
#                 )
#                 total += actual_price * line.quantity

#             # 3. Determine status
#             status_name = "cart_approved" if not issues else "rejected"
#             order_status = await self._get_order_status_by_name(session, status_name)

#             # 4. Create order
#             order = Order(
#                 order_date=datetime.now(timezone.utc),
#                 user_profile_id=user.id,
#                 order_status_id=order_status.id,
#             )
#             session.add(order)
#             await session.flush()  # get order.id

#             # 5. Create order lines
#             for line in verified_lines:
#                 order_line = OrderLine(
#                     order_id=order.id,
#                     product_item_id=line.product_item_id,
#                     quantity=line.quantity,
#                     price=line.expected_unit_price,
#                 )
#                 session.add(order_line)

#             await session.commit()

#             return CartValidationResult(
#                 order_id=order.id,
#                 status=status_name,
#                 total=total,
#                 lines=verified_lines,
#                 issues=issues,
#             )

#     async def get_order(self, order_id: uuid.UUID) -> OrderStatusResponse | None:
#         async with self.session_factory() as session:
#             order = await session.get(Order, order_id)
#             if not order:
#                 return None

#             # Load status name
#             order_status = await session.get(OrderStatus, order.order_status_id)

#             # Load order lines
#             stmt = select(OrderLine).where(OrderLine.order_id == order_id)
#             result = await session.exec(stmt)
#             order_lines = list(result.all())

#             lines = [
#                 CartLineItem(
#                     product_item_id=ol.product_item_id,
#                     quantity=ol.quantity,
#                     expected_unit_price=ol.price,
#                 )
#                 for ol in order_lines
#             ]

#             total = sum(ol.price * ol.quantity for ol in order_lines)

#             return OrderStatusResponse(
#                 order_id=order.id,
#                 status=order_status.name,
#                 total=total,
#                 created_at=order.order_date,
#                 lines=lines,
#             )

#     # -------------------- Private helpers ---------------

#     async def _get_order_status_by_name(
#         self, session: "AsyncSession", name: str
#     ) -> OrderStatus:
#         stmt = select(OrderStatus).where(OrderStatus.name == name)
#         result = await session.exec(stmt)
#         status = result.one_or_none()
#         if not status:
#             raise ValueError(f"OrderStatus '{name}' not found. Seed the database.")
#         return status

#     async def _find_user_by_phone(
#         self, session: "AsyncSession", phone_number: str
#     ) -> UserProfile | None:
#         stmt = select(UserProfile).where(UserProfile.phone_number == phone_number)
#         result = await session.exec(stmt)
#         return result.one_or_none()

#     async def _create_guest_user(
#         self, session: "AsyncSession", customer: CustomerInfo
#     ) -> UserProfile:
#         user = UserProfile(
#             phone_number=customer.phone_number,
#             given_name=customer.given_name,
#             surname=customer.surname,
#             email=customer.email,
#         )
#         session.add(user)
#         await session.flush()

#         phone = UserPhone(
#             user_id=user.id,
#             phone_number=customer.phone_number,
#             is_primary=True,
#         )
#         session.add(phone)
#         await session.flush()

#         return user

#     async def _resolve_or_create_customer(
#         self, session: "AsyncSession", customer: CustomerInfo
#     ) -> UserProfile:
#         user = await self._find_user_by_phone(session, customer.phone_number)
#         if user:
#             return user
#         return await self._create_guest_user(session, customer)
