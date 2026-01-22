from sqlmodel import SQLModel, create_engine

from src.auth import models  # noqa
from src.shop.orm import orders, products  # noqa

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

# using "check_same_thread": False is reccomended in sqlmodel-docs
# But we need to make sure we don't share the same session in more than one request
connect_args = {"check_same_thread": False}


engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)


# I need to run this once somehow
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


# def create_price(name, description, base_price, currency, level, interval):
#     with Session(engine) as session:
#         price = Price(
#             name=name,
#             description=description,
#             base_price=base_price,
#             currency=currency,
#             level=level,
#             interval=interval,
#         )
#         session.add(price)
#         session.commit()


# def create_user(email, name):
#     with Session(engine) as session:
#         user = User(email=email, name=name)
#         session.add(user)
#         session.commit()


# I decided to try and use ids instead of objects. While sqlmodel tutorial did the other way
# might change in the future
# def create_subscription(user_id, price_id, renewable, status, start_date, end_date):
#     """
#     This is database level function. It shouldn't be called to initiate subscription
#     """
#     with Session(engine) as session:
#         subscription = Subscription(
#             user_id=user_id,
#             price_id=price_id,
#             renewable=renewable,
#             status=status,
#             start_date=start_date,
#             end_date=end_date,
#         )
#         session.add(subscription)
#         session.commit()
