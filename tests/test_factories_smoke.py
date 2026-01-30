"""Smoke test: verify factories + db_helpers produce valid DB rows."""

import pytest

from tests.utils.db_helpers import (
    create_brand,
    create_product,
    create_product_item,
    create_supply_batch,
)


@pytest.fixture
async def session(session_factory, _cleanup):
    async with session_factory() as s:
        yield s


async def test_create_brand(session):
    brand = await create_brand(session)
    assert brand.id is not None
    assert brand.name


async def test_create_product_builds_full_chain(session):
    product = await create_product(session)
    assert product.id is not None
    assert product.brand_id is not None
    assert product.product_category is not None


async def test_create_product_item_builds_full_chain(session):
    item = await create_product_item(session, sale_price=4999)
    assert item.id is not None
    assert item.sale_price == 4999
    assert item.product_id is not None
    assert item.color_id is not None
    assert item.size_id is not None


async def test_create_supply_batch_builds_full_chain(session):
    batch = await create_supply_batch(session, quantity_received=100)
    assert batch.id is not None
    assert batch.quantity_received == 100
    assert batch.product_item_id is not None
    assert batch.supplier_id is not None


async def test_shared_dependencies(session):
    """Two product items can share the same product."""
    product = await create_product(session)
    item1 = await create_product_item(session, product=product)
    item2 = await create_product_item(session, product=product)
    assert item1.product_id == item2.product_id
    assert item1.id != item2.id
