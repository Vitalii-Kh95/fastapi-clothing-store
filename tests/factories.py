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

from factory.base import Factory
from factory.declarations import LazyAttribute, LazyFunction, Sequence
from faker import Faker

from src.models.auth import UserProfile
from src.models.products import (
    Brand,
    Product,
    ProductCategory,
    ProductColor,
    ProductImage,
    ProductItem,
    ProductReview,
    ProductSize,
    ProductTag,
    SizeCategory,
    Supplier,
    SupplyBatch,
)

fake = Faker()

SIZES_BY_CATEGORY = {
    "Clothing": ["XS", "S", "M", "L", "XL", "XXL", "2XL", "3XL"],
    "Shoes": ["EU 35", "EU 36", "EU 37", "EU 38", "EU 39", "EU 40", "EU 41", "EU 42", "EU 43", "EU 44", "EU 45"],
}


# ── Leaf models (no FK dependencies) ──────────────────────────────


class BrandFactory(Factory):
    class Meta:  # type: ignore
        model = Brand

    name = LazyFunction(lambda: fake.company())
    description = LazyFunction(lambda: fake.sentence())


class SizeCategoryFactory(Factory):
    class Meta:  # type: ignore
        model = SizeCategory

    name = "Clothing"  # override with "Shoes" when needed


class ProductColorFactory(Factory):
    class Meta:  # type: ignore
        model = ProductColor

    color_name = LazyFunction(lambda: fake.color_name())
    color_code = LazyFunction(lambda: fake.hex_color())
    sort_order = Sequence(lambda n: n)


class SupplierFactory(Factory):
    class Meta:  # type: ignore
        model = Supplier

    name = LazyFunction(lambda: fake.company())


# ── Models with FK dependencies ───────────────────────────────────
# FK fields default to uuid4() so the factory is callable standalone,
# but in fixtures you override them with real persisted IDs.


class ProductCategoryFactory(Factory):
    class Meta:  # type: ignore
        model = ProductCategory

    category_name = LazyFunction(
        lambda: fake.random_element(
            ["Men's Wear", "Women's Wear", "Shoes", "Outerwear", "Sportswear"]
        )
    )
    category_image = LazyFunction(lambda: f"/images/categories/{fake.slug()}.jpg")
    category_description = LazyFunction(lambda: fake.sentence())
    size_category_id = LazyFunction(uuid.uuid4)
    parent_category_id = None  # root category by default


class ProductSizeFactory(Factory):
    class Meta:  # type: ignore
        model = ProductSize
        exclude = ["category"]

    category = "Clothing"
    size_name = LazyAttribute(lambda o: fake.random_element(SIZES_BY_CATEGORY[o.category]))
    sort_order = Sequence(lambda n: n)
    size_category_id = LazyFunction(uuid.uuid4)

    @classmethod
    def _adjust_kwargs(cls, **kwargs):
        category = kwargs.get("category", "Clothing")
        if category not in SIZES_BY_CATEGORY:
            raise ValueError(f"Unknown size category {category!r}. Valid: {list(SIZES_BY_CATEGORY)}")
        return kwargs


class ProductFactory(Factory):
    class Meta:  # type: ignore
        model = Product

    name = LazyFunction(
        lambda: f"{fake.color_name()} {fake.random_element(['Jacket', 'T-Shirt', 'Pants', 'Hoodie', 'Sneakers'])}"
    )
    description = LazyFunction(lambda: fake.paragraph(nb_sentences=2))
    about = LazyFunction(lambda: {"material": fake.word(), "care": "Machine wash"})
    brand_id = LazyFunction(uuid.uuid4)
    product_category_id = LazyFunction(uuid.uuid4)


class ProductItemFactory(Factory):
    class Meta:  # type: ignore
        model = ProductItem

    sku = LazyFunction(
        lambda: f"{fake.bothify('??-####', letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ')}"
    )
    sale_price = LazyFunction(lambda: fake.random_int(min=999, max=29999))
    in_stock = LazyFunction(lambda: fake.random_int(min=0, max=200))
    product_id = LazyFunction(uuid.uuid4)
    color_id = LazyFunction(uuid.uuid4)
    size_id = LazyFunction(uuid.uuid4)


class ProductImageFactory(Factory):
    class Meta:  # type: ignore
        model = ProductImage

    image_path = LazyFunction(lambda: f"/images/products/{fake.slug()}.jpg")
    sort_order = Sequence(lambda n: n)
    product_item_id = LazyFunction(uuid.uuid4)


class SupplyBatchFactory(Factory):
    class Meta:  # type: ignore
        model = SupplyBatch

    quantity_received = LazyFunction(lambda: fake.random_int(min=10, max=500))
    cost_per_unit = LazyFunction(lambda: fake.random_int(min=500, max=15000))
    received_date = LazyFunction(lambda: datetime.now(timezone.utc))
    quantity_remaining = LazyAttribute(lambda o: o.quantity_received)
    product_item_id = LazyFunction(uuid.uuid4)
    supplier_id = LazyFunction(uuid.uuid4)


class UserProfileFactory(Factory):
    class Meta:  # type: ignore
        model = UserProfile

    full_name = LazyFunction(lambda: fake.name())
    phone_number = Sequence(lambda n: f"+1{n:010d}")


class ProductReviewFactory(Factory):
    class Meta:  # type: ignore
        model = ProductReview

    rating = LazyFunction(lambda: fake.random_int(min=1, max=5))
    text = LazyFunction(lambda: fake.sentence())
    created_at = LazyFunction(lambda: datetime.now(timezone.utc))
    user_profile_id = LazyFunction(uuid.uuid4)
    product_id = LazyFunction(uuid.uuid4)


class ProductTagFactory(Factory):
    class Meta:  # type: ignore
        model = ProductTag

    name = LazyFunction(lambda: fake.word())
