# import uuid
# from datetime import datetime
# from typing import TYPE_CHECKING

# # import stripe
# from sqlmodel import Field, Relationship, SQLModel

# if TYPE_CHECKING:
#     from models.products import ProductItem
#     from src.auth.models import UserProfile


# # OrderLine
# class OrderLineBase(SQLModel):
#     quantity: int
#     price: int


# class OrderLine(OrderLineBase, table=True):
#     __tablename__ = "order_lines"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     product_item_id: uuid.UUID | None = Field(foreign_key="product_items.id")
#     order_id: uuid.UUID | None = Field(foreign_key="orders.id")

#     product_item: "ProductItem" = Relationship()
#     order: "Order" = Relationship(back_populates="order_lines")


# class OrderLineCreate(OrderLineBase):
#     product_item_id: uuid.UUID | None
#     order_id: uuid.UUID | None


# class OrderLineUpdate(SQLModel):
#     # I don't think anything there should be mutable
#     ...


# class OrderLinePublic(OrderLineBase):
#     id: uuid.UUID | None
#     product_item_id: uuid.UUID | None
#     order_id: uuid.UUID | None


# # PaymentProviderCountry
# class PaymentProviderCountry(SQLModel, table=True):
#     __tablename__ = "payment_providers_countries"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     payment_provider_id: uuid.UUID | None = Field(foreign_key="payment_providers.id")
#     country_id: uuid.UUID | None = Field(foreign_key="countries.id")
#     active: bool

#     country: "Country" = Relationship(back_populates="payment_provider_links")
#     payment_provider: "PaymentProvider" = Relationship(back_populates="country_links")


# # PaymentProvider
# class PaymentProviderBase(SQLModel):
#     name: str
#     active: bool


# class PaymentProvider(PaymentProviderBase, table=True):
#     __tablename__ = "payment_providers"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     country_links: list[PaymentProviderCountry] = Relationship(
#         back_populates="payment_provider"
#     )

#     payment_attempts: list["PaymentAttempt"] = Relationship(
#         back_populates="payment_provider"
#     )


# class PaymentProviderUpdate(SQLModel):
#     name: str | None = None
#     active: bool | None = None


# class PaymentProviderCreate(PaymentProviderBase): ...


# class PaymentProviderPublic(PaymentProviderBase):
#     id: uuid.UUID | None


# # PaymentAttempt
# class PaymentAttemptBase(SQLModel): ...


# class PaymentAttempt(PaymentAttemptBase, table=True):
#     __tablename__ = "payment_attempts"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     order_id: uuid.UUID | None = Field(foreign_key="orders.id")
#     currency: str
#     amount: int
#     payment_provider_id: uuid.UUID | None = Field(foreign_key="payment_providers.id")
#     payment_status_id: uuid.UUID | None = Field(foreign_key="payment_statuses.id")
#     provider_payment_id: str

#     order: "Order" = Relationship(back_populates="payment_attempts")
#     payment_provider: PaymentProvider = Relationship(back_populates="payment_attempts")
#     payment_status: "PaymentStatus" = Relationship(back_populates="payment_attempt")


# class PaymentAttemptCreate(PaymentAttemptBase):
#     order_id: uuid.UUID | None
#     payment_provider_id: uuid.UUID | None
#     currency: str
#     amount: int


# class PaymentAttemptUpdate(SQLModel):
#     payment_status_id: uuid.UUID | None | None = None


# class PaymentAttemptPublic(PaymentAttemptBase):
#     id: uuid.UUID | None
#     order_id: uuid.UUID | None
#     currency: str
#     amount: int
#     payment_provider_id: uuid.UUID | None
#     payment_status_id: uuid.UUID | None
#     provider_payment_id: str  # external service payment identifier


# # PaymentStatus
# class PaymentStatusBase(SQLModel):
#     name: str


# class PaymentStatus(PaymentStatusBase, table=True):
#     __tablename__ = "payment_statuses"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     payment_attempt: "PaymentAttempt" = Relationship(back_populates="payment_status")


# class PaymentStatusCreate(PaymentStatusBase): ...


# class PaymentStatusUpdate(SQLModel):
#     name: str | None = None


# class PaymentStatusPublic(PaymentStatusBase):
#     id: uuid.UUID | None
#     name: str


# # Shipment
# class ShipmentBase(SQLModel):
#     tracking_number: str
#     city: str
#     address_line_1: str
#     address_line_2: str
#     postal_code: str


# class Shipment(ShipmentBase, table=True):
#     __tablename__ = "shipments"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     order_id: uuid.UUID | None = Field(foreign_key="orders.id")
#     delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
#     shipping_status_id: uuid.UUID | None = Field(foreign_key="shipping_statuses.id")
#     provider_shipment_id: str  # external service shipment identifier

#     order: "Order" = Relationship(back_populates="shipments")
#     delivery_provider: "DeliveryProvider" = Relationship(back_populates="shipments")
#     shipping_status: "ShippingStatus" = Relationship(back_populates="shipment")


# class ShipmentUpdate(SQLModel):
#     # I don't think either address or ids should be mutable
#     shipping_status_id: uuid.UUID | None | None = None


# class ShipmentCreate(ShipmentBase):
#     order_id: uuid.UUID | None
#     delivery_provider_id: uuid.UUID | None
#     country_id: uuid.UUID | None
#     region_id: uuid.UUID | None
#     provider_shipment_id: str  # external service shipment identifier


# class ShipmentPublic(ShipmentBase):
#     id: uuid.UUID | None
#     order_id: uuid.UUID | None
#     delivery_provider_id: uuid.UUID | None
#     shipping_status_id: uuid.UUID | None
#     provider_shipment_id: str  # external service shipment identifier
#     country_id: uuid.UUID | None
#     region_id: uuid.UUID | None


# # Order
# class OrderBase(SQLModel): ...


# class Order(OrderBase, table=True):
#     __tablename__ = "orders"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     order_date: datetime
#     user_profile_id: uuid.UUID | None = Field(foreign_key="user_profiles.id")
#     order_status_id: uuid.UUID | None = Field(foreign_key="order_statuses.id")

#     user_profile: "UserProfile" = Relationship(back_populates="orders")
#     order_status: "OrderStatus" = Relationship(back_populates="order")
#     order_lines: list["OrderLine"] = Relationship(back_populates="order")
#     shipments: list["Shipment"] = Relationship(back_populates="order")
#     payment_attempts: list["PaymentAttempt"] = Relationship(back_populates="order")


# class OrderUpdate(SQLModel):
#     order_status_id: uuid.UUID | None | None = None


# class OrderCreate(OrderBase):
#     user_profile_id: uuid.UUID | None


# class OrderPublic(OrderBase):
#     id: uuid.UUID | None
#     user_profile_id: uuid.UUID | None
#     order_status_id: uuid.UUID | None


# # OrderStatus
# class OrderStatusBase(SQLModel):
#     name: str


# class OrderStatus(OrderStatusBase, table=True):
#     __tablename__ = "order_statuses"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     order: "Order" = Relationship(back_populates="order_status")


# class OrderStatusUpdate(SQLModel):
#     name: str | None = None


# class OrderStatusCreate(OrderStatusBase):
#     pass


# class OrderStatusPublic(OrderStatusBase):
#     id: uuid.UUID | None


# # DeliveryProviderRegion
# class DeliveryProviderRegion(SQLModel, table=True):
#     __tablename__ = "delivery_providers_regions"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
#     region_id: uuid.UUID | None = Field(foreign_key="regions.id")
#     active: bool

#     delivery_provider: "DeliveryProvider" = Relationship(back_populates="region_links")
#     region: "Region" = Relationship(back_populates="delivery_provider_links")


# # Region
# class RegionBase(SQLModel):
#     name: str
#     code: str


# class Region(RegionBase, table=True):
#     __tablename__ = "regions"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     country_id: uuid.UUID | None = Field(foreign_key="countries.id")

#     country: "Country" = Relationship(back_populates="regions")
#     delivery_provider_links: list["DeliveryProviderRegion"] = Relationship(
#         back_populates="region"
#     )


# class RegionUpdate(SQLModel):
#     name: str | None = None
#     code: str | None = None


# class RegionCreate(RegionBase):
#     country_id: uuid.UUID | None


# class RegionPublic(RegionBase):
#     id: uuid.UUID | None
#     country_id: uuid.UUID | None


# class RegionPublicWithCountry(RegionBase):
#     id: uuid.UUID | None
#     country: "Country | None" = None


# # DeliveryProviderCountry
# class DeliveryProviderCountry(SQLModel, table=True):
#     __tablename__ = "delivery_providers_countries"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
#     delivery_provider_id: uuid.UUID | None = Field(foreign_key="delivery_providers.id")
#     country_id: uuid.UUID | None = Field(foreign_key="countries.id")
#     active: bool

#     delivery_provider: "DeliveryProvider" = Relationship(back_populates="country_links")
#     country: "Country" = Relationship(back_populates="delivery_provider_links")


# # DeliveryProvider
# class DeliveryProviderBase(SQLModel):
#     name: str
#     active: bool


# class DeliveryProvider(DeliveryProviderBase, table=True):
#     __tablename__ = "delivery_providers"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     country_links: list["DeliveryProviderCountry"] = Relationship(
#         back_populates="delivery_provider"
#     )
#     region_links: list["DeliveryProviderRegion"] = Relationship(
#         back_populates="delivery_provider"
#     )
#     shipments: list["Shipment"] = Relationship(back_populates="delivery_provider")


# class DeliveryProviderUpdate(SQLModel):
#     name: str | None = None
#     active: bool | None = None


# class DeliveryProviderCreate(DeliveryProviderBase):
#     pass


# class DeliveryProviderPublic(DeliveryProviderBase):
#     id: uuid.UUID | None


# class DeliveryProviderPublicWithCountries(DeliveryProviderPublic):
#     country_links: list["CountryPublic"] = []


# # ShippingStatus: pending, packed, shipped, delivered
# class ShippingStatusBase(SQLModel):
#     name: str


# class ShippingStatus(ShippingStatusBase, table=True):
#     __tablename__ = "shipping_statuses"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     shipment: "Shipment" = Relationship(back_populates="shipping_status")


# class ShippingStatusUpdate(SQLModel):
#     name: str | None = None


# class ShippingStatusCreate(ShippingStatusBase):
#     pass


# class ShippingStatusPublic(ShippingStatusBase):
#     id: uuid.UUID | None


# # Country
# class CountryBase(SQLModel):
#     name: str
#     code: str


# class Country(CountryBase, table=True):
#     __tablename__ = "countries"
#     id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

#     delivery_provider_links: list["DeliveryProviderCountry"] = Relationship(
#         back_populates="country"
#     )
#     payment_provider_links: list["PaymentProviderCountry"] = Relationship(
#         back_populates="country"
#     )
#     regions: list["Region"] = Relationship(back_populates="country")


# class CountryUpdate(SQLModel):
#     name: str | None = None
#     code: str | None = None


# class CountryCreate(CountryBase):
#     pass


# class CountryPublic(CountryBase):
#     id: uuid.UUID | None
