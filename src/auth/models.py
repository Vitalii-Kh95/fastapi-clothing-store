import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

# import stripe
from sqlmodel import Field, Relationship, SQLModel

from src.auth.app.schemas import (
    GroupBase,
    PermissionBase,
    UserPhoneBase,
    UserProfileBase,
)

if TYPE_CHECKING:
    from src.models.orders import Order
    from src.models.products import ProductReview


# UserProfile
class UserProfile(UserProfileBase, table=True):
    __tablename__ = "user_profiles"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    sign_up_date: datetime | None = Field(default=None)
    registered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    hashed_password: str = Field(exclude=True)

    phones: list["UserPhone"] = Relationship(back_populates="user_profile")
    groups: list["Group"] = Relationship(
        back_populates="users", link_model=UserProfileGroup
    )
    orders: list["Order"] = Relationship(back_populates="user_profile")
    reviews: list["ProductReview"] = Relationship(back_populates="user_profile")

    def __repr__(self):
        return f"UserProfile(email={self.email}, given_name={self.given_name}, surname={self.surname}, sign_up_date={self.sign_up_date})"


# UserPhone
class UserPhone(UserPhoneBase, table=True):
    __tablename__ = "user_phones"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    created_at: datetime

    user_profile: "UserProfile" = Relationship(back_populates="phones")


# Group
class Group(GroupBase, table=True):
    __tablename__ = "groups"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

    users: list["UserProfile"] = Relationship(
        back_populates="groups", link_model=UserProfileGroup
    )
    permissions: list["Permission"] = Relationship(
        back_populates="groups", link_model=GroupPermission
    )


# Permission
class Permission(PermissionBase, table=True):
    __tablename__ = "permissions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

    groups: list["Group"] = Relationship(
        back_populates="permissions", link_model=GroupPermission
    )


# UserProfileGroup
class UserProfileGroup(SQLModel, table=True):
    __tablename__ = "user_profiles_groups"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_profile_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    group_id: uuid.UUID = Field(foreign_key="groups.id")


# GroupPermission
class GroupPermission(SQLModel, table=True):
    __tablename__ = "groups_permissions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    group_id: uuid.UUID = Field(foreign_key="groups.id")
    permission_id: uuid.UUID = Field(foreign_key="permissions.id")
