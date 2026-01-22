import uuid
from typing import TYPE_CHECKING

from sqlmodel import SQLModel, Field, Relationship

if TYPE_CHECKING:
    from src.shop.adapters.orm.shipments import Country


# PaymentStatus
class PaymentStatus(SQLModel, table=True):
    __tablename__ = "payment_statuses"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str

    payment_attempts: list["PaymentAttempt"] = Relationship(
        back_populates="payment_status"
    )


# PaymentProvider
class PaymentProvider(SQLModel, table=True):
    __tablename__ = "payment_providers"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    active: bool

    country_links: list["PaymentProviderCountry"] = Relationship(
        back_populates="payment_provider"
    )
    payment_attempts: list["PaymentAttempt"] = Relationship(
        back_populates="payment_provider"
    )


# PaymentProviderCountry
class PaymentProviderCountry(SQLModel, table=True):
    __tablename__ = "payment_providers_countries"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    payment_provider_id: uuid.UUID | None = Field(foreign_key="payment_providers.id")
    country_id: uuid.UUID | None = Field(foreign_key="countries.id")
    active: bool

    country: "Country" = Relationship(back_populates="payment_provider_links")
    payment_provider: PaymentProvider = Relationship(back_populates="country_links")


# PaymentAttempt
class PaymentAttempt(SQLModel, table=True):
    __tablename__ = "payment_attempts"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    order_id: uuid.UUID | None = Field(foreign_key="orders.id")
    currency: str
    amount: int
    payment_provider_id: uuid.UUID | None = Field(foreign_key="payment_providers.id")
    payment_status_id: uuid.UUID | None = Field(foreign_key="payment_statuses.id")
    provider_payment_id: str

    # order relationship removed - Order is imperatively mapped
    # Access via: session.query(Order).filter_by(id=payment_attempt.order_id)
    payment_provider: PaymentProvider = Relationship(back_populates="payment_attempts")
    payment_status: PaymentStatus = Relationship(back_populates="payment_attempts")
