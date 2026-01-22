from passlib.hash import pbkdf2_sha256
from sqlmodel import Session, desc, select

from .app.schemas import UserProfileCreate
from .models import UserProfile


def generate_passwd_hash(password: str) -> str:
    hash = pbkdf2_sha256.hash(password)
    return hash


class UserService:
    def get_user_by_email(self, email: str, session: Session) -> UserProfile | None:
        statement = select(UserProfile).where(UserProfile.email == email)
        result = session.exec(statement)
        user = result.first()
        return user

    def user_exists(self, email: str, session: Session) -> bool:
        user = self.get_user_by_email(email, session)
        return user is not None

    def create_user(
        self, user_data: UserProfileCreate, session: Session
    ) -> UserProfile:
        user_data_dict = user_data.model_dump()
        new_user = UserProfile(**user_data_dict)
        new_user.hashed_password = generate_passwd_hash(user_data_dict["password"])

        session.add(new_user)
        session.commit()
        session.refresh(new_user)
        return new_user

    def get_all_users(self, session: Session) -> list[UserProfile]:
        statement = select(UserProfile).order_by(desc(UserProfile.registered_at))
        result = session.exec(statement)
        users = result.all()
        return list(users)
