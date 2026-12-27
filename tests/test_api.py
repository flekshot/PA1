import pytest

from tests.helpers import csrf, log_in


@pytest.fixture
def client(client):
    log_in(client, "Student 0")
    return client


@pytest.fixture
def other(app):
    """A second student in another browser."""
    other = app.test_client()
    log_in(other, "Student 1")
    return other


def post(client, body):
    return client.post("/api/bookings", json=body, headers={"X-CSRF-Token": csrf(client)})


def test_at03_free_slot_is_listed_until_booked(client, data):
    assert len(client.get("/api/slots").json) == 1
    body = {"slot_id": data["slot"], "topic": "Exam"}
    assert post(client, body).status_code == 201
    assert client.get("/api/slots").json == []


def test_at04_second_booking_gets_409(client, other, data):
    body = {"slot_id": data["slot"], "topic": "Exam"}
    post(client, body)
    assert post(other, body).status_code == 409


def test_at05_cancel_returns_204(client, data):
    new_id = post(client, {"slot_id": data["slot"], "topic": "Exam"}).json["id"]
    response = client.delete(f"/api/bookings/{new_id}", headers={"X-CSRF-Token": csrf(client)})
    assert response.status_code == 204


@pytest.mark.parametrize("body", [{}, [], {"slot_id": "x", "topic": "Exam"}, {"slot_id": 1, "topic": " "}])
def test_bad_input_gets_400(client, body):
    assert post(client, body).status_code == 400


def test_unknown_slot_gets_404(client):
    body = {"slot_id": 999, "topic": "Exam"}
    assert post(client, body).status_code == 404
