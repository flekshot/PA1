"""Registration and password check. No Flask request code and no SQL here."""
import re
from datetime import datetime, timezone

from werkzeug.security import check_password_hash, generate_password_hash

from . import booking

MIN_PASSWORD = 8
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
# Checked when the email is unknown, so both failures take the same time.
DUMMY_HASH = generate_password_hash("no such user")


class InvalidInput(Exception):
    """The registration data is not acceptable; the text is shown to the user."""


def register(db, name, email, password, role, consent):
    name, email = name.strip(), email.strip().lower()
    if not name:
        raise InvalidInput("Enter your name.")
    if not EMAIL.fullmatch(email):
        raise InvalidInput("Enter a valid email.")
    if len(password) < MIN_PASSWORD:
        raise InvalidInput(f"The password needs at least {MIN_PASSWORD} characters.")
    if not consent:
        raise InvalidInput("Consent to data processing is required.")
    consent_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return booking.add_user(
        db, name, role, email, generate_password_hash(password), consent_at
    )


def check_login(db, email, password):
    """Return the user, or None if the email or the password is wrong."""
    user = booking.find_user(db, email.strip().lower())
    correct = check_password_hash(user["password_hash"] if user else DUMMY_HASH, password)
    return user if user and correct else None
