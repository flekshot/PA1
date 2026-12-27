"""Fill booking.db with demo data (invented names)."""
import secrets

from app import auth, booking

booking.init_db("booking.db")
db = booking.connect("booking.db")
if db.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
    print("Demo data already exists.")
else:
    password = secrets.token_urlsafe(9)  # random, so no password is kept in Git
    auth.register(db, "Demo Student", "student@example.com", password, "student", True)
    teacher = auth.register(db, "Demo Teacher", "teacher@example.com", password, "teacher", True)
    for hour in (9, 10, 11):
        booking.add_slot(db, teacher, f"2027-01-11T{hour:02}:00:00Z")
    print("Demo data created. Log in as student@example.com or teacher@example.com.")
    print(f"Password for both (shown only once): {password}")
db.close()
