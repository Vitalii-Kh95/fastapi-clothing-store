import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .auth import UserProfile
    from .payments import PaymentProviderCountry
    from .shipments import DeliveryProviderCountry, Shipment


# Country
class Country(SQLModel, table=True):
    __tablename__ = "countries"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str
    code: str

    addresses: list["Address"] = Relationship(back_populates="country")
    delivery_provider_links: list["DeliveryProviderCountry"] = Relationship(
        back_populates="country"
    )
    payment_provider_links: list["PaymentProviderCountry"] = Relationship(
        back_populates="country"
    )


# Address
class Address(SQLModel, table=True):
    __tablename__ = "addresses"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    recipient_name: str
    phone: str
    city: str
    administrative_area: str | None = None
    address_line_1: str
    address_line_2: str | None = None
    postal_code: str | None = None
    delivery_instructions: str | None = None
    country_id: uuid.UUID = Field(foreign_key="countries.id")
    user_profile_id: uuid.UUID = Field(foreign_key="user_profiles.id")

    country: Country = Relationship(back_populates="addresses")
    user_profile: "UserProfile" = Relationship(back_populates="addresses")
    shipments: list["Shipment"] = Relationship(back_populates="address")
