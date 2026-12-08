
import bcrypt
from database import get_user_by_email

def hash_password(password):

    password_bytes = password.encode("utf-8")

    salt = bcrypt.gensalt()

    hashed_password = bcrypt.hashpw(
        password_bytes,
        salt
    )

    return hashed_password.decode("utf-8")


def verify_password(password, hashed_password):

    password_bytes = password.encode("utf-8")
    hashed_bytes = hashed_password.encode("utf-8")

    return bcrypt.checkpw(
        password_bytes,
        hashed_bytes
    )


def login_user(email, password):

    user = get_user_by_email(email)

    # Check whether the user exists
    if not user:
        return None, "Invalid email or password."

    # Verify password
    if not user["PasswordHash"]:
        return None, "Invalid email or password."

    if not verify_password(password, user["PasswordHash"]):
        return None, "Invalid email or password."

    # Check account status
    if not user["IsActive"]:
        return None, "Your account is inactive. Contact Admin."

    # Check assigned role
    if not user["RoleName"]:
        return None, "No role assigned. Contact Admin."

    return user, "Login successful!"
