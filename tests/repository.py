import uuid

from sqlmodel import Session

from application.repository import SqlAlchemyRepository
from models.products import SupplyBatchCreate


def test_repository_can_save_a_batch(session: Session):
    fake_product_item_id = uuid.uuid4()
    fake_supplier_id = uuid.uuid4()
    batch = SupplyBatchCreate(
        quantity_received=50,
        cost_per_unit=100,
        product_item_id=fake_product_item_id,
        supplier_id=fake_supplier_id,
    )
    repo = SqlAlchemyRepository(session)
    repo.add(batch)
    session.commit()
    rows = list(
        session.execute(
            'SELECT reference, sku, _purchased_quantity, eta FROM "batches"'
        )
    )
    assert rows == [(50, 100, fake_product_item_id, fake_supplier_id)]
