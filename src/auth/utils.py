# from passlib.context import CryptContext

# PASSWORD_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")

from passlib.hash import pbkdf2_sha256

# def generate_passwd_hash(password: str) -> str:
#     hash = PASSWORD_CONTEXT.hash(password)

#     return hash
# def verify_password(password: str, hash: str) -> bool:
#     return PASSWORD_CONTEXT.verify(password, hash)


def generate_passwd_hash(password: str) -> str:
    hash = pbkdf2_sha256.hash(password)
    return hash


def verify_password(password: str, hash: str) -> bool:
    return pbkdf2_sha256.verify(password, hash)


# def generate_passwd_hash(plain_password: str) -> str:
#     """Hash a password to be stored in the database"""
#     # Temporary: Just use a dummy hash for now
#     return "dummy_hash_" + plain_password[:10]


# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """Verify a password against its hash"""
#     # Temporary: Just check if dummy hash matches
#     return hashed_password == "dummy_hash_" + plain_password[:10]
