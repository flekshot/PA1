import pytest

from app import booking
from app.web import create_app
from tests.helpers import add_user


@pytest.fixture
def path(tmp_path):
    file = str(tmp_path / "test.db")
    booking.init_db(file)
    return file


@pytest.fixture
def data(path):
    db = booking.connect(path)
    teacher = add_user(db, "Teacher", "teacher")
    students = [add_user(db, f"Student {i}", "student") for i in range(50)]
    slot = booking.add_slot(db, teacher, "2027-01-11T09:00:00Z")
    yield {"db": db, "teacher": teacher, "students": students, "slot": slot}
    db.close()


@pytest.fixture
def app(path, data):
    return create_app(path, secret_key="test-key")


@pytest.fixture
def client(app):
    return app.test_client()
