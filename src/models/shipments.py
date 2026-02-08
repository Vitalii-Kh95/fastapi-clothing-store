import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .locations import Address, Country
    from .orders import Order


# ShippingStatus
class ShippingStatus(SQLModel, table=True):
    __tablename__ = "shipping_statuses"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str

    shipments: list["Shipment"] = Relationship(back_populates="shipping_status")


# DeliveryProvider
class DeliveryProvider(SQLModel, table=True):
    __tablename__ = "delivery_providers"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    active: bool

    country_links: list["DeliveryProviderCountry"] = Relationship(
        back_populates="delivery_provider"
    )
    shipments: list["Shipment"] = Relationship(back_populates="delivery_provider")


# DeliveryProviderCountry
class DeliveryProviderCountry(SQLModel, table=True):
    __tablename__ = "delivery_providers_countries"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
    country_id: uuid.UUID | None = Field(foreign_key="countries.id")
    active: bool

    delivery_provider: DeliveryProvider = Relationship(back_populates="country_links")
    country: "Country" = Relationship(back_populates="delivery_provider_links")


# Shipment
class Shipment(SQLModel, table=True):
    __tablename__ = "shipments"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    tracking_number: str
    order_id: uuid.UUID | None = Field(foreign_key="orders.id")
    address_id: uuid.UUID = Field(foreign_key="addresses.id")
    delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
    shipping_status_id: uuid.UUID | None = Field(foreign_key="shipping_statuses.id")
    provider_shipment_id: str

    order: "Order" = Relationship(back_populates="shipments")
    address: "Address" = Relationship(back_populates="shipments")
    delivery_provider: DeliveryProvider = Relationship(back_populates="shipments")
    shipping_status: ShippingStatus = Relationship(back_populates="shipments")
