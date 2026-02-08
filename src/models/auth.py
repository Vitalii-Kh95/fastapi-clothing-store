import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from pydantic import EmailStr
from sqlalchemy import Column, DateTime
from sqlmodel import Field, Relationship, SQLModel

from src.app.schemas import (
    UserPhoneBase,
    UserProfileBase,
)

if TYPE_CHECKING:
    from .locations import Address
    from .orders import Order
    from .products import ProductReview


# Link models (must be defined first)
class UserProfileGroup(SQLModel, table=True):
    __tablename__ = "user_profiles_groups"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_profile_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    group_id: uuid.UUID = Field(foreign_key="groups.id")


class GroupPermission(SQLModel, table=True):
    __tablename__ = "groups_permissions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    group_id: uuid.UUID = Field(foreign_key="groups.id")
    permission_id: uuid.UUID = Field(foreign_key="permissions.id")


# UserProfile
class UserProfile(UserProfileBase, table=True):
    __tablename__ = "user_profiles"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    phone_number: str
    email: EmailStr | None = Field(default=None)
    sign_up_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True)),
    )
    hashed_password: str = Field(default="", exclude=True)

    phones: list["UserPhone"] = Relationship(back_populates="user_profile")
    groups: list["Group"] = Relationship(
        back_populates="users", link_model=UserProfileGroup
    )
    addresses: list["Address"] = Relationship(back_populates="user_profile")
    orders: list["Order"] = Relationship(back_populates="user_profile")
    reviews: list["ProductReview"] = Relationship(back_populates="user_profile")

    def __repr__(self):
        return f"UserProfile(email={self.email}, full_name={self.full_name}, sign_up_date={self.sign_up_date})"


# UserPhone
class UserPhone(UserPhoneBase, table=True):
    __tablename__ = "user_phones"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    user_profile: "UserProfile" = Relationship(back_populates="phones")
    verified_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column=Column(DateTime(timezone=True)),
    )


# Group
class GroupBase(SQLModel):
    name: str
    description: str  # note: 'admin, manager, user, guest'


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
class Permission(SQLModel, table=True):
    __tablename__ = "permissions"  # type: ignore
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    code: str
    description: str
    groups: list["Group"] = Relationship(
        back_populates="permissions", link_model=GroupPermission
    )
