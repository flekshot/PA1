"""Add a teacher account. Run: python add_teacher.py"""
import os
from getpass import getpass

from app import auth, booking

path = os.environ.get("BOOKING_DB", "booking.db")
booking.init_db(path)
db = booking.connect(path)
try:
    auth.register(
        db,
        name=input("Name: "),
        email=input("Email: "),
        password=getpass("Password: "),
        role="teacher",
        consent=input("Has the teacher agreed to data processing? (yes/no): ").strip().lower() == "yes",
    )
    print("Teacher added.")
except auth.InvalidInput as problem:
    print(problem)
except booking.EmailTaken:
    print("This email is already registered.")
finally:
    db.close()
