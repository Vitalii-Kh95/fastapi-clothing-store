import asyncio
import logging
import uuid
from dataclasses import dataclass
from typing import Any, Callable

logger = logging.getLogger(__name__)


# -------------------- Events ---------------
@dataclass
class PaymentAuthorized:
    order_id: uuid.UUID
    payment_attempt_id: uuid.UUID
    provider_payment_id: str


@dataclass
class PaymentCompleted:
    order_id: uuid.UUID
    payment_attempt_id: uuid.UUID


@dataclass
class PaymentFailed:
    order_id: uuid.UUID
    payment_attempt_id: uuid.UUID
    reason: str


@dataclass
class PaymentExpired:
    order_id: uuid.UUID
    payment_attempt_id: uuid.UUID


@dataclass
class OrderPaid:
    order_id: uuid.UUID
    total: int
    customer_phone: str
    customer_email: str | None


@dataclass
class OrderCancelled:
    order_id: uuid.UUID


# -------------------- EventBus ---------------
# class EventBus:
#     """In-process async event bus.

#     Handlers run concurrently via asyncio.gather.
#     Errors in one handler don't affect others (logged, not re-raised).
#     Replaceable with a message queue later.
#     """

#     def __init__(self) -> None:
#         self._handlers: dict[type, list[Callable]] = {}

#     def subscribe(self, event_type: type, handler: Callable) -> None:
#         self._handlers.setdefault(event_type, []).append(handler)

#     async def publish(self, event: Any) -> None:
#         handlers = self._handlers.get(type(event), [])
#         if not handlers:
#             return

#         results = await asyncio.gather(
#             *(handler(event) for handler in handlers),
#             return_exceptions=True,
#         )
#         for handler, result in zip(handlers, results):
#             if isinstance(result, Exception):
#                 logger.error(
#                     "Handler %s failed for %s: %s",
#                     handler.__name__,
#                     type(event).__name__,
#                     result,
#                 )
