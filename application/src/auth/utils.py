from passlib.context import CryptContext

PASSWORD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_passwd_hash(plain_password: str) -> str:
    """Hash a password to be stored in the database"""
    return PASSWORD_CONTEXT.hash(plain_password)
