"""
Model factories for test data generation.

Each factory produces a model instance with fake but valid field values.
FK fields default to random UUIDs — override them with real IDs in fixtures.
Factories only build objects; fixtures handle DB persistence.

Usage in fixtures:
    brand = BrandFactory()
    session.add(brand)

    product = ProductFactory(brand_id=brand.id, product_category=category.id)
    session.add(product)
"""

import uuid
from datetime import datetime, timezone

import factory
from faker import Faker

from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductImage,
    ProductItem,
    ProductSize,
    SizeCategory,
    Supplier,
    SupplyBatch,
)

fake = Faker()


# ── Leaf models (no FK dependencies) ──────────────────────────────


class BrandFactory(factory.Factory):
    class Meta:
        model = Brand

    name = factory.LazyFunction(lambda: fake.company())
    description = factory.LazyFunction(lambda: fake.sentence())


class SizeCategoryFactory(factory.Factory):
    class Meta:
        model = SizeCategory

    name = factory.LazyFunction(
        lambda: fake.random_element(["Clothing", "Shoes", "Accessories"])
    )


class ProductColorFactory(factory.Factory):
    class Meta:
        model = ProductColor

    color_name = factory.LazyFunction(lambda: fake.color_name())
    color_code = factory.LazyFunction(lambda: fake.hex_color())
    sort_order = factory.Sequence(lambda n: n)


class SupplierFactory(factory.Factory):
    class Meta:
        model = Supplier

    name = factory.LazyFunction(lambda: fake.company())


# ── Models with FK dependencies ───────────────────────────────────
# FK fields default to uuid4() so the factory is callable standalone,
# but in fixtures you override them with real persisted IDs.


class ProductCategoryFactory(factory.Factory):
    class Meta:
        model = ProductCategory

    category_name = factory.LazyFunction(
        lambda: fake.random_element(
            ["Men's Wear", "Women's Wear", "Shoes", "Outerwear", "Sportswear"]
        )
    )
    category_image = factory.LazyFunction(lambda: f"/images/categories/{fake.slug()}.jpg")
    category_description = factory.LazyFunction(lambda: fake.sentence())
    size_category_id = factory.LazyFunction(uuid.uuid4)
    parent_category_id = None  # root category by default


class ProductSizeFactory(factory.Factory):
    class Meta:
        model = ProductSize

    size_name = factory.LazyFunction(
        lambda: fake.random_element(["XS", "S", "M", "L", "XL", "XXL"])
    )
    sort_order = factory.Sequence(lambda n: n)
    size_category_id = factory.LazyFunction(uuid.uuid4)


class ProductFactory(factory.Factory):
    class Meta:
        model = Product

    name = factory.LazyFunction(
        lambda: f"{fake.color_name()} {fake.random_element(['Jacket', 'T-Shirt', 'Pants', 'Hoodie', 'Sneakers'])}"
    )
    description = factory.LazyFunction(lambda: fake.paragraph(nb_sentences=2))
    about = factory.LazyFunction(lambda: {"material": fake.word(), "care": "Machine wash"})
    brand_id = factory.LazyFunction(uuid.uuid4)
    product_category = factory.LazyFunction(uuid.uuid4)  # this is the FK field name


class ProductItemFactory(factory.Factory):
    class Meta:
        model = ProductItem

    sku = factory.LazyFunction(
        lambda: f"{fake.bothify('??-####', letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ')}"
    )
    sale_price = factory.LazyFunction(lambda: fake.random_int(min=999, max=29999))
    in_stock = factory.LazyFunction(lambda: fake.random_int(min=0, max=200))
    product_id = factory.LazyFunction(uuid.uuid4)
    color_id = factory.LazyFunction(uuid.uuid4)
    size_id = factory.LazyFunction(uuid.uuid4)


class ProductImageFactory(factory.Factory):
    class Meta:
        model = ProductImage

    image_path = factory.LazyFunction(lambda: f"/images/products/{fake.slug()}.jpg")
    sort_order = factory.Sequence(lambda n: n)
    product_item_id = factory.LazyFunction(uuid.uuid4)


class SupplyBatchFactory(factory.Factory):
    class Meta:
        model = SupplyBatch

    quantity_received = factory.LazyFunction(lambda: fake.random_int(min=10, max=500))
    cost_per_unit = factory.LazyFunction(lambda: fake.random_int(min=500, max=15000))
    received_date = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    quantity_remaining = factory.LazyAttribute(lambda o: o.quantity_received)
    product_item_id = factory.LazyFunction(uuid.uuid4)
    supplier_id = factory.LazyFunction(uuid.uuid4)
