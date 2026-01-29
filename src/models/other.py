import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .payments import PaymentProviderCountry
    from .shipments import DeliveryProviderCountry, DeliveryProviderRegion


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
