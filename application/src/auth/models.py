import uuid
from datetime import datetime

# import stripe
from sqlmodel import Field, Relationship, SQLModel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.orders import Order


# UserProfileGroup
class UserProfileGroup(SQLModel, table=True):
    __tablename__ = "user_profiles_groups"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_profile_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    group_id: uuid.UUID = Field(foreign_key="groups.id")

    user_profile: "UserProfile" = Relationship(back_populates="group_links")
    group: "Group" = Relationship(back_populates="user_links")


# GroupPermission
class GroupPermission(SQLModel, table=True):
    __tablename__ = "groups_permissions"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    group_id: uuid.UUID = Field(foreign_key="groups.id")
    permission_id: uuid.UUID = Field(foreign_key="permissions.id")

    group: "Group" = Relationship(back_populates="permission_links")
    permission: "Permission" = Relationship(back_populates="group_links")


# UserProfile
class UserProfileBase(SQLModel):
    given_name: str
    surname: str
    email: str


class UserProfile(UserProfileBase, table=True):
    __tablename__ = "user_profiles"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    sign_up_date: datetime
    registered_at: datetime
    hashed_password: str = Field(exclude=True)

    phones: list["UserPhone"] = Relationship(back_populates="user_profile")
    groups: list["Group"] = Relationship(back_populates="users")
    orders: list["Order"] = Relationship(back_populates="user_profile")

    def __repr__(self):
        return f"UserProfile(id={self.id}, email={self.email}, given_name={self.given_name}, surname={self.surname}, sign_up_date={self.sign_up_date}, registered_at={self.registered_at})"


class UserLogin(SQLModel):
    email: str
    password: str


class UserProfileCreate(UserProfileBase):
    password: str


class UserProfileUpdate(SQLModel):
    given_name: str | None = None
    surname: str | None = None
    email: str | None = None
    password: str | None = None


class UserProfilePublic(UserProfileBase):
    id: uuid.UUID
    sign_up_date: datetime
    registered_at: datetime
    hashed_password: str


# UserPhone
class UserPhoneBase(SQLModel):
    phone_number: str
    is_primary: bool
    verified_at: datetime


class UserPhone(UserPhoneBase, table=True):
    __tablename__ = "user_phones"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user_profiles.id")
    created_at: datetime

    user_profile: "UserProfile" = Relationship(back_populates="phones")


class UserPhoneCreate(UserPhoneBase):
    pass


class UserPhoneUpdate(SQLModel):
    phone_number: str | None = None
    is_primary: bool | None = None


class UserPhonePublic(UserPhoneBase):
    id: uuid.UUID
    created_at: datetime


# Group
class GroupBase(SQLModel):
    name: str
    description: str  # note: 'admin, manager, user, guest'


class Group(GroupBase, table=True):
    __tablename__ = "groups"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

    permission_links: list[GroupPermission] = Relationship(back_populates="group")


class GroupCreate(GroupBase):
    pass


class GroupUpdate(SQLModel):
    name: str | None = None
    description: str | None = None


class GroupPublic(GroupBase):
    id: uuid.UUID


# Permission
class PermissionBase(SQLModel):
    code: str
    description: str


class Permission(PermissionBase, table=True):
    __tablename__ = "permissions"
    id: uuid.UUID | None = Field(default_factory=uuid.uuid4, primary_key=True)

    group_links: list[Group] = Relationship(back_populates="permission")


class PermissionCreate(PermissionBase): ...


class PermissionUpdate(SQLModel):
    code: str | None = None
    description: str | None = None


class PermissionPublic(PermissionBase):
    id: uuid.UUID
