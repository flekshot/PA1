"""Shared by the tests and measure_race.py."""
from werkzeug.security import generate_password_hash

from app import booking

PASSWORD = "test-password"
PASSWORD_HASH = generate_password_hash(PASSWORD)  # hashing is slow, so do it once


def email_of(name):
    return name.lower().replace(" ", "") + "@example.com"


def add_user(db, name, role):
    return booking.add_user(
        db, name, role, email_of(name), PASSWORD_HASH, "2027-01-01T00:00:00Z"
    )


def csrf(client):
    """Open a page, as a browser does, and return the token of this session."""
    client.get("/login")
    with client.session_transaction() as session:
        return session["csrf"]


def submit(client, url, **form):
    return client.post(url, data={"csrf_token": csrf(client), **form})


def log_in(client, name, password=PASSWORD):
    return submit(client, "/login", email=email_of(name), password=password)
