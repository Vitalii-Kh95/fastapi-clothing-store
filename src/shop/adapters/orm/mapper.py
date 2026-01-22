"""
ORM Mapper initialization.

Call start_mappers() once at application startup before using the ORM.
"""


def start_mappers():
    """Initialize all imperative mappings. Must be called before any ORM operations."""
    from src.shop.adapters.orm.products import start_mappers as start_product_mappers
    from src.shop.adapters.orm.orders import start_mappers as start_order_mappers

    start_product_mappers()
    start_order_mappers()
