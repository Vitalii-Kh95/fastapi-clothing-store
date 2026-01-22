# from datetime import datetime
# import uuid
# import pytest  # noqa
# from sqlmodel import Session, create_engine, SQLModel
# from sqlmodel.pool import StaticPool  # noqa

# from src.shop.repository import SqlAlchemyRepository
# from models.products import SupplyBatch, SupplyBatchCreate
# from models.orders import OrderLineCreate, OrderLine

# @pytest.fixture(name="session")
# def session_fixture():
#     engine = create_engine(
#         "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
#     )
#     SQLModel.metadata.create_all(engine)
#     with Session(engine) as session:
#         yield session


# def test_repository_can_save_a_batch(session: Session):
#     fake_product_item_id = uuid.uuid4()
#     fake_supplier_id = uuid.uuid4()
#     batch = SupplyBatchCreate(
#         quantity_received=50,
#         cost_per_unit=100,
#         product_item_id=fake_product_item_id,
#         supplier_id=fake_supplier_id,
#     )
#     repo = SqlAlchemyRepository(session)
#     repo.add(batch)
#     session.commit()
#     rows = list(
#         session.execute(
#             'SELECT quantity_received, cost_per_unit, product_item_id, supplier_id FROM "supply_batches"'
#         )
#     )
#     assert rows == [(50, 100, fake_product_item_id, fake_supplier_id)]


# def insert_order_line(session: Session):
#     fake_product_item_id = uuid.uuid4()
#     fake_order_id = uuid.uuid4()
#     order_line = OrderLine(12, 100, fake_product_item_id, fake_order_id)
#     session.add(order_line)
#     # session.execute( 
#     # 'INSERT INTO order_lines (orderid, sku, qty)'
#     # ' VALUES ("order1", "GENERIC-SOFA", 12)'
#     # )

#     [[orderline_id]] = session.execute(
#     'SELECT id FROM order_lines WHERE order_id=:order_id AND product_item_id=:product_item_id',
#     dict(order_id=fake_order_id, product_item_id=fake_product_item_id)
#     )

#     return orderline_id

# def insert_batch(session: Session) -> uuid.UUID:
#     fake_product_item_id = uuid.uuid4()
#     fake_supplier_id = uuid.uuid4()
#     supply_batch = SupplyBatch(
#         100,
#         fake_product_item_id,
#         fake_supplier_id,
#         datetime.now(),
#         100,
#     )
#     session.add(supply_batch)
#     session.commit()
#     session.refresh(supply_batch)

#     return supply_batch.id

# def insert_allocation(session: Session, orderline_id: uuid.UUID, batch_id: uuid.UUID):
#     pass

# def test_repository_can_retrieve_a_batch_with_allocations(session: Session):
#     orderline_id = insert_order_line(session)
#     batch1_id = insert_batch(session, "batch1")
#     insert_batch(session, "batch2")
#     insert_allocation(session, orderline_id, batch1_id)
#     repo = SqlAlchemyRepository(session)
#     retrieved = repo.get("batch1")
#     expected = SupplyBatchCreate("batch1", "GENERIC-SOFA", 100, eta=None)
#     assert retrieved == expected # Batch.__eq__ сравнивает только ссылку
#     assert retrieved.sku == expected.sku
#     assert retrieved._purchased_quantity == expected._purchased_quantity
#     assert retrieved._allocations == {OrderLineCreate("order1", "GENERIC-SOFA", 12),
#     }
