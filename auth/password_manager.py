import bcrypt


def hash_password(password: str) -> str:
    if not isinstance(password, str):
        raise ValueError("Password must be text.")

    password_bytes = password.encode("utf-8")

    if not password_bytes or len(password_bytes) > 72:
        raise ValueError("Password must contain 1 to 72 UTF-8 bytes.")

    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)

    return hashed.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not isinstance(password, str) or not password_hash:
        return False

    password_bytes = password.encode("utf-8")

    if not password_bytes or len(password_bytes) > 72:
        return False

    try:
        return bcrypt.checkpw(
            password_bytes,
            password_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False
