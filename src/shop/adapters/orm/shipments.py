import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from src.shop.adapters.orm.payments import PaymentProviderCountry


# Country
class Country(SQLModel, table=True):
    __tablename__ = "countries"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    code: str

    regions: list["Region"] = Relationship(back_populates="country")
    delivery_provider_links: list["DeliveryProviderCountry"] = Relationship(
        back_populates="country"
    )
    payment_provider_links: list["PaymentProviderCountry"] = Relationship(
        back_populates="country"
    )


# Region
class Region(SQLModel, table=True):
    __tablename__ = "regions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    code: str
    country_id: uuid.UUID | None = Field(foreign_key="countries.id")

    country: Country = Relationship(back_populates="regions")
    delivery_provider_links: list["DeliveryProviderRegion"] = Relationship(
        back_populates="region"
    )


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
    region_links: list["DeliveryProviderRegion"] = Relationship(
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
    country: Country = Relationship(back_populates="delivery_provider_links")


# DeliveryProviderRegion
class DeliveryProviderRegion(SQLModel, table=True):
    __tablename__ = "delivery_providers_regions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
    region_id: uuid.UUID | None = Field(foreign_key="regions.id")
    active: bool

    delivery_provider: DeliveryProvider = Relationship(back_populates="region_links")
    region: Region = Relationship(back_populates="delivery_provider_links")


# Shipment
class Shipment(SQLModel, table=True):
    __tablename__ = "shipments"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    tracking_number: str
    city: str
    address_line_1: str
    address_line_2: str
    postal_code: str
    order_id: uuid.UUID | None = Field(foreign_key="orders.id")
    delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
    shipping_status_id: uuid.UUID | None = Field(foreign_key="shipping_statuses.id")
    provider_shipment_id: str

    # order relationship removed - Order is imperatively mapped
    # Access via: session.query(Order).filter_by(id=shipment.order_id)
    delivery_provider: DeliveryProvider = Relationship(back_populates="shipments")
    shipping_status: ShippingStatus = Relationship(back_populates="shipments")
