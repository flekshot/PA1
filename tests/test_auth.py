"""Login, privacy and access control. Test IDs match the SRS."""
import pytest

from app import auth, booking
from app.web import create_app
from tests.helpers import PASSWORD, csrf, log_in, submit

NEW_USER = {"name": "New Student", "email": "New@Example.com", "password": "long-enough", "consent": "on"}


@pytest.mark.parametrize("name, heading", [("Student 0", b"Free consultation slots"), ("Teacher", b"Teacher home")])
def test_at01_correct_login_opens_the_home_page_of_the_role(client, name, heading):
    response = log_in(client, name)
    assert response.status_code == 302 and response.location == "/"
    assert heading in client.get("/").data


@pytest.mark.parametrize("name, password", [("Student 0", "wrong-password"), ("Nobody", PASSWORD)])
def test_at01_wrong_password_or_email_is_refused(client, name, password):
    response = log_in(client, name, password)
    assert response.status_code == 401
    assert b"Wrong email or password." in response.data
    assert client.get("/").location == "/login"


def test_at11_registration_stores_a_hash_and_the_consent_date(client, data):
    assert submit(client, "/register", **NEW_USER).status_code == 302
    user = booking.find_user(data["db"], "new@example.com")
    assert user["password_hash"].startswith("scrypt:")
    assert NEW_USER["password"] not in user["password_hash"]
    today = data["db"].execute("SELECT date('now')").fetchone()[0]
    assert user["consent_at"].startswith(today)
    assert b"New Student" in client.get("/").data  # already logged in


def test_at11_only_the_agreed_personal_data_is_stored(data):
    columns = {row["name"] for row in data["db"].execute("PRAGMA table_info(users)")}
    assert columns == {"id", "name", "email", "password_hash", "role", "consent_at"}


@pytest.mark.parametrize("change", [{"consent": None}, {"name": " "}, {"email": "x"}, {"password": "short"}])
def test_at11_registration_without_consent_or_with_bad_data_is_refused(client, data, change):
    form = {key: value for key, value in {**NEW_USER, **change}.items() if value is not None}
    assert submit(client, "/register", **form).status_code == 400
    assert booking.find_user(data["db"], "new@example.com") is None


def test_email_can_be_registered_only_once_in_any_case(client):
    assert submit(client, "/register", **{**NEW_USER, "email": "STUDENT0@example.com"}).status_code == 409


def test_nobody_can_register_as_a_teacher_on_the_site(client, data):
    submit(client, "/register", **NEW_USER, role="teacher")
    assert booking.find_user(data["db"], "new@example.com")["role"] == "student"


def test_teacher_account_can_log_in(data):
    auth.register(data["db"], "T", "t@example.com", "long-enough", "teacher", True)
    assert auth.check_login(data["db"], "T@example.com ", "long-enough")["role"] == "teacher"


@pytest.mark.parametrize("method, url", [("GET", "/api/slots"), ("POST", "/api/bookings"), ("DELETE", "/api/bookings/1")])
def test_at12_api_needs_a_login_and_ignores_the_old_header(client, data, method, url):
    headers = {"X-CSRF-Token": csrf(client), "X-User-Id": str(data["students"][0])}
    assert client.open(url, method=method, headers=headers).status_code == 401


def test_at12_another_students_booking_cannot_be_cancelled(client, data):
    booking_id = booking.book(data["db"], data["slot"], data["students"][1], "Topic")
    log_in(client, "Student 0")
    response = client.delete(f"/api/bookings/{booking_id}", headers={"X-CSRF-Token": csrf(client)})
    assert response.status_code == 404
    row = data["db"].execute("SELECT status FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    assert row["status"] == "active"


def test_at12_teacher_cannot_use_student_actions(client, data):
    log_in(client, "Teacher")
    headers = {"X-CSRF-Token": csrf(client)}
    body = {"slot_id": data["slot"], "topic": "Exam"}
    assert client.post("/api/bookings", json=body, headers=headers).status_code == 403
    assert client.delete("/api/bookings/1", headers=headers).status_code == 403


def test_logout_ends_the_session(client):
    log_in(client, "Student 0")
    assert submit(client, "/logout").status_code == 302
    assert client.get("/api/slots").status_code == 401


@pytest.mark.parametrize("token", ["", "wrong", "неверно"])
def test_forms_without_the_right_csrf_token_are_refused(client, token):
    log_in(client, "Student 0")
    csrf(client)
    for url in ("/login", "/register", "/logout"):
        assert client.post(url, data={"csrf_token": token}).status_code == 400
    assert client.post("/api/bookings", json={}).status_code == 400
    assert client.get("/api/slots").status_code == 200  # still logged in


def test_csrf_is_refused_before_any_page_was_opened(client):
    assert client.post("/login", data={"csrf_token": ""}).status_code == 400


def test_app_does_not_start_without_a_secret_key(path, monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        create_app(path)
