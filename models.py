# class Product(ProductBase, table=True):
#     id: int | None = Field(default=None, primary_key=True)
#     prices: list["Price"] = Relationship(back_populates="product", cascade_delete=True)
#     external_id: str = Field(index=True, unique=True, nullable=False)

#     @classmethod
#     def create_with_stripe(
#         cls, session, name: str, description: str | None = None, level: int = 1
#     ):
#         stripe_product = stripe.Product.create(name=name, description=description)
#         db_product = Product.model_validate(
#             {
#                 "name": name,
#                 "description": description,
#                 "level": level,
#                 "external_id": stripe_product.id,
#             }
#         )
#         session.add(db_product)
#         session.commit()
#         session.refresh(db_product)
#         return db_product


# class Subscription(SubscriptionBase, table=True):
#     """
#     This represents Subscription of a user.
#     """

#     __table_args__: tuple[UniqueConstraint] = (UniqueConstraint("user_id", "price_id"),)

#     id: int | None = Field(default=None, primary_key=True)
#     user_id: int | None = Field(default=None, foreign_key="user.id")
#     price_id: int | None = Field(default=None, foreign_key="price.id")

#     user: "User" = Relationship(back_populates="price_links")
#     price: "Price" = Relationship(back_populates="user_links")
