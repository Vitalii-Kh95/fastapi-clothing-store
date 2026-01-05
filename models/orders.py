import uuid
from datetime import datetime

# import stripe
from sqlmodel import Field, Relationship, SQLModel
from models.products import ProductItem
from models.users import UserProfile


# OrderLine
class OrderLineBase(SQLModel):
    quantity: int
    price: int


class OrderLine(OrderLineBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    product_item_id: uuid.UUID = Field(foreign_key="product_item.id")
    order_id: uuid.UUID = Field(foreign_key="order.id")

    product_item: "ProductItem" = Relationship(back_populates="order_lines")
    order: "Order" = Relationship(back_populates="order_lines")


class OrderLineCreate(OrderLineBase):
    product_item_id: uuid.UUID
    order_id: uuid.UUID


class OrderLineUpdate(SQLModel):
    # I don't think anything there should be mutable
    ...


class OrderLinePublic(OrderLineBase):
    id: uuid.UUID
    product_item_id: uuid.UUID
    order_id: uuid.UUID


# PaymentProviderCountry
class PaymentProviderCountry(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    payment_provider_id: uuid.UUID
    country_id: uuid.UUID
    active: bool

    country: "Country" = Relationship(back_populates="payment_provider_links")
    payment_provider: "PaymentProvider" = Relationship(back_populates="country_links")


# PaymentProvider
class PaymentProviderBase(SQLModel):
    name: str
    active: bool


class PaymentProvider(PaymentProviderBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    country_links: list[PaymentProviderCountry] = Relationship(
        back_populates="payment_provider"
    )

    payment_attempts: list["PaymentAttempt"] = Relationship(
        back_populates="payment_provider"
    )


class PaymentProviderUpdate(SQLModel):
    name: str | None = None
    active: bool | None = None


class PaymentProviderCreate(PaymentProviderBase): ...


class PaymentProviderPublic(PaymentProviderBase):
    id: uuid.UUID


# PaymentAttempt
class PaymentAttemptBase(SQLModel): ...


class PaymentAttempt(PaymentAttemptBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    order_id: uuid.UUID = Field(foreign_key="order.id")
    currency: str
    amount: int
    payment_provider_id: uuid.UUID = Field(foreign_key="payment_provider.id")
    payment_status_id: uuid.UUID = Field(foreign_key="payment_status.id")
    provider_payment_id: str

    order: "Order" = Relationship(back_populates="payment_attempts")
    payment_provider: PaymentProvider = Relationship(back_populates="payment_attempts")
    payment_status: "PaymentStatus" = Relationship(back_populates="payment_attempt")


class PaymentAttemptCreate(PaymentAttemptBase):
    order_id: uuid.UUID
    payment_provider_id: uuid.UUID
    currency: str
    amount: int


class PaymentAttemptUpdate(SQLModel):
    payment_status_id: uuid.UUID | None = None


class PaymentAttemptPublic(PaymentAttemptBase):
    id: uuid.UUID
    order_id: uuid.UUID
    currency: str
    amount: int
    payment_provider_id: uuid.UUID
    payment_status_id: uuid.UUID
    provider_payment_id: str  # external service payment identifier


# PaymentStatus
class PaymentStatusBase(SQLModel):
    name: str


class PaymentStatus(PaymentStatusBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    payment_attempt: "PaymentAttempt" = Relationship(back_populates="payment_status")


class PaymentStatusCreate(PaymentStatusBase): ...


class PaymentStatusUpdate(SQLModel):
    name: str | None = None


class PaymentStatusPublic(PaymentStatusBase):
    id: uuid.UUID
    name: str


# Shipment
class ShipmentBase(SQLModel):
    tracking_number: str
    city: str
    address_line_1: str
    address_line_2: str
    postal_code: str


class Shipment(ShipmentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    order_id: uuid.UUID = Field(foreign_key="order.id")
    delivery_provider_id: uuid.UUID = Field(foreign_key="delivery_provider.id")
    shipping_status_id: uuid.UUID = Field(foreign_key="shipping_status.id")
    provider_shipment_id: str  # external service shipment identifier

    order: "Order" = Relationship(back_populates="shipments")
    delivery_provider: "DeliveryProvider" = Relationship(back_populates="shipments")
    shipping_status: "ShippingStatus" = Relationship(back_populates="shipment")


class ShipmentUpdate(SQLModel):
    # I don't think either address or ids should be mutable
    shipping_status_id: uuid.UUID | None = None


class ShipmentCreate(ShipmentBase):
    order_id: uuid.UUID
    delivery_provider_id: uuid.UUID
    country_id: uuid.UUID
    region_id: uuid.UUID
    provider_shipment_id: str  # external service shipment identifier


class ShipmentPublic(ShipmentBase):
    id: uuid.UUID
    order_id: uuid.UUID
    delivery_provider_id: uuid.UUID
    shipping_status_id: uuid.UUID
    provider_shipment_id: str  # external service shipment identifier
    country_id: uuid.UUID
    region_id: uuid.UUID


# Order
class OrderBase(SQLModel): ...


class Order(OrderBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    order_date: datetime
    user_profile_id: uuid.UUID = Field(foreign_key="user_profile.id")
    order_status_id: uuid.UUID = Field(foreign_key="order_status.id")

    user_profile: "UserProfile" = Relationship(back_populates="orders")
    order_status: "OrderStatus" = Relationship(back_populates="order")
    order_lines: list["OrderLine"] = Relationship(back_populates="order")
    shipments: list["Shipment"] = Relationship(back_populates="order")
    payment_attempts: list["PaymentAttempt"] = Relationship(back_populates="order")


class OrderUpdate(SQLModel):
    order_status_id: uuid.UUID | None = None


class OrderCreate(OrderBase):
    user_profile_id: uuid.UUID


class OrderPublic(OrderBase):
    id: uuid.UUID
    user_profile_id: uuid.UUID
    order_status_id: uuid.UUID


# OrderStatus
class OrderStatusBase(SQLModel):
    name: str


class OrderStatus(OrderStatusBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    order: "Order" = Relationship(back_populates="order_status")


class OrderStatusUpdate(SQLModel):
    name: str | None = None


class OrderStatusCreate(OrderStatusBase):
    pass


class OrderStatusPublic(OrderStatusBase):
    id: uuid.UUID


# DeliveryProviderRegion
class DeliveryProviderRegion(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    delivery_provider_id: uuid.UUID = Field(foreign_key="delivery_provider.id")
    country_id: uuid.UUID = Field(foreign_key="country.id")
    active: bool

    delivery_provider: "DeliveryProvider" = Relationship(back_populates="region_links")
    region: "Region" = Relationship(back_populates="delivery_provider_links")


# Region
class RegionBase(SQLModel):
    name: str
    code: str


class Region(RegionBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    country_id: uuid.UUID = Field(foreign_key="country.id")

    country: "Country" = Relationship(back_populates="regions")
    delivery_provider_links: list["DeliveryProvider"] = Relationship(
        back_populates="region"
    )


class RegionUpdate(SQLModel):
    name: str | None = None
    code: str | None = None


class RegionCreate(RegionBase):
    country_id: uuid.UUID


class RegionPublic(RegionBase):
    id: uuid.UUID
    country_id: uuid.UUID


class RegionPublicWithCountry(RegionBase):
    id: uuid.UUID
    country: "Country | None" = None


# DeliveryProviderCountry
class DeliveryProviderCountry(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    delivery_provider_id: uuid.UUID = Field(foreign_key="delivery_provider.id")
    country_id: uuid.UUID = Field(foreign_key="country.id")
    active: bool

    delivery_provider: "DeliveryProvider" = Relationship(back_populates="country_links")
    country: "Country" = Relationship(back_populates="delivery_provider_links")


# DeliveryProvider
class DeliveryProviderBase(SQLModel):
    name: str
    active: bool


class DeliveryProvider(DeliveryProviderBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    country_links: list["Country"] = Relationship(back_populates="delivery_provider")
    region_links: list["DeliveryProviderRegion"] = Relationship(
        back_populates="delivery_provider"
    )
    shipments: list["Shipment"] = Relationship(back_populates="delivery_provider")


class DeliveryProviderUpdate(SQLModel):
    name: str | None = None
    active: bool | None = None


class DeliveryProviderCreate(DeliveryProviderBase):
    pass


class DeliveryProviderPublic(DeliveryProviderBase):
    id: uuid.UUID


class DeliveryProviderPublicWithCountries(DeliveryProviderPublic):
    country_links: list["CountryPublic"] = []


# ShippingStatus: pending, packed, shipped, delivered
class ShippingStatusBase(SQLModel):
    name: str


class ShippingStatus(ShippingStatusBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    shipment: "Shipment" = Relationship(back_populates="shipping_status")


class ShippingStatusUpdate(SQLModel):
    name: str | None = None


class ShippingStatusCreate(ShippingStatusBase):
    pass


class ShippingStatusPublic(ShippingStatusBase):
    id: uuid.UUID


# Country
class CountryBase(SQLModel):
    name: str
    code: str


class Country(CountryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    delivery_provider_links: list["DeliveryProvider"] = Relationship(
        back_populates="country"
    )
    payment_provider_links: list["PaymentProvider"] = Relationship(
        back_populates="country"
    )
    regions: list["Region"] = Relationship(back_populates="country")


class CountryUpdate(SQLModel):
    name: str | None = None
    code: str | None = None


class CountryCreate(CountryBase):
    pass


class CountryPublic(CountryBase):
    id: uuid.UUID
