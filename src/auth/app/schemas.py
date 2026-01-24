from dataclasses import dataclass
import uuid
from datetime import datetime

from pydantic import BaseModel
from sqlmodel import SQLModel


@dataclass
class AuthResult:
    user_id: str
    access_token: str
    refresh_token: str


# UserProfile
class UserProfileBase(SQLModel):
    given_name: str
    surname: str
    email: str


class UserProfileLogin(SQLModel):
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
    sign_up_date: datetime | None
    registered_at: datetime
    hashed_password: str


# UserPhone
class UserPhoneBase(SQLModel):
    phone_number: str
    is_primary: bool
    verified_at: datetime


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


class PermissionCreate(PermissionBase): ...


class PermissionUpdate(SQLModel):
    code: str | None = None
    description: str | None = None


class PermissionPublic(PermissionBase):
    id: uuid.UUID
