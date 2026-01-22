import uuid
from datetime import datetime

from pydantic import BaseModel


# OrderLine
class OrderLineBase(BaseModel):
    quantity: int
    price: int


class OrderLineCreate(OrderLineBase):
    product_item_id: uuid.UUID | None
    order_id: uuid.UUID | None


class OrderLineUpdate(BaseModel):
    # I don't think anything there should be mutable
    ...


class OrderLinePublic(OrderLineBase):
    id: uuid.UUID | None
    product_item_id: uuid.UUID | None
    order_id: uuid.UUID | None


# PaymentProvider
class PaymentProviderBase(BaseModel):
    name: str
    active: bool


class PaymentProviderUpdate(BaseModel):
    name: str | None = None
    active: bool | None = None


class PaymentProviderCreate(PaymentProviderBase): ...


class PaymentProviderPublic(PaymentProviderBase):
    id: uuid.UUID | None


# PaymentAttempt
class PaymentAttemptBase(BaseModel): ...


class PaymentAttemptCreate(PaymentAttemptBase):
    order_id: uuid.UUID | None
    payment_provider_id: uuid.UUID | None
    currency: str
    amount: int


class PaymentAttemptUpdate(BaseModel):
    payment_status_id: uuid.UUID | None | None = None


class PaymentAttemptPublic(PaymentAttemptBase):
    id: uuid.UUID | None
    order_id: uuid.UUID | None
    currency: str
    amount: int
    payment_provider_id: uuid.UUID | None
    payment_status_id: uuid.UUID | None
    provider_payment_id: str  # external service payment identifier


# PaymentStatus
class PaymentStatusBase(BaseModel):
    name: str


class PaymentStatusCreate(PaymentStatusBase): ...


class PaymentStatusUpdate(BaseModel):
    name: str | None = None


class PaymentStatusPublic(PaymentStatusBase):
    id: uuid.UUID | None
    name: str


# Shipment
class ShipmentBase(BaseModel):
    tracking_number: str
    city: str
    address_line_1: str
    address_line_2: str
    postal_code: str


class ShipmentUpdate(BaseModel):
    # I don't think either address or ids should be mutable
    shipping_status_id: uuid.UUID | None | None = None


class ShipmentCreate(ShipmentBase):
    order_id: uuid.UUID | None
    delivery_provider_id: uuid.UUID | None
    country_id: uuid.UUID | None
    region_id: uuid.UUID | None
    provider_shipment_id: str  # external service shipment identifier


class ShipmentPublic(ShipmentBase):
    id: uuid.UUID | None
    order_id: uuid.UUID | None
    delivery_provider_id: uuid.UUID | None
    shipping_status_id: uuid.UUID | None
    provider_shipment_id: str  # external service shipment identifier
    country_id: uuid.UUID | None
    region_id: uuid.UUID | None


# Order
class OrderBase(BaseModel): ...


class OrderUpdate(BaseModel):
    order_status_id: uuid.UUID | None | None = None


class OrderCreate(OrderBase):
    user_profile_id: uuid.UUID | None


class OrderPublic(OrderBase):
    id: uuid.UUID | None
    user_profile_id: uuid.UUID | None
    order_status_id: uuid.UUID | None


# OrderStatus
class OrderStatusBase(BaseModel):
    name: str


class OrderStatusUpdate(BaseModel):
    name: str | None = None


class OrderStatusCreate(OrderStatusBase):
    pass


class OrderStatusPublic(OrderStatusBase):
    id: uuid.UUID | None


# Region
class RegionBase(BaseModel):
    name: str
    code: str


class RegionUpdate(BaseModel):
    name: str | None = None
    code: str | None = None


class RegionCreate(RegionBase):
    country_id: uuid.UUID | None


class RegionPublic(RegionBase):
    id: uuid.UUID | None
    country_id: uuid.UUID | None


class RegionPublicWithCountry(RegionBase):
    id: uuid.UUID | None
    country: str | None = None


# DeliveryProvider
class DeliveryProviderBase(BaseModel):
    name: str
    active: bool


class DeliveryProviderUpdate(BaseModel):
    name: str | None = None
    active: bool | None = None


class DeliveryProviderCreate(DeliveryProviderBase):
    pass


class DeliveryProviderPublic(DeliveryProviderBase):
    id: uuid.UUID | None


class DeliveryProviderPublicWithCountries(DeliveryProviderPublic):
    country_links: list["CountryPublic"] = []


# ShippingStatus: pending, packed, shipped, delivered
class ShippingStatusBase(BaseModel):
    name: str


class ShippingStatusUpdate(BaseModel):
    name: str | None = None


class ShippingStatusCreate(ShippingStatusBase):
    pass


class ShippingStatusPublic(ShippingStatusBase):
    id: uuid.UUID | None


# Country
class CountryBase(BaseModel):
    name: str
    code: str


class CountryUpdate(BaseModel):
    name: str | None = None
    code: str | None = None


class CountryCreate(CountryBase):
    pass


class CountryPublic(CountryBase):
    id: uuid.UUID | None
