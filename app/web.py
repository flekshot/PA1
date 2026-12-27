"""HTTP layer: turns requests into calls to booking.py and auth.py."""
import os
import secrets
from functools import wraps

from flask import Flask, g, jsonify, redirect, render_template, request, session, url_for

from . import auth, booking


def refuse(status, message):
    """An error answer: JSON for the API, plain text for pages."""
    if request.path.startswith("/api/"):
        return jsonify(error=message), status
    return message, status, {"Content-Type": "text/plain; charset=utf-8"}


def csrf_token():
    """A random value kept in the session; every form must send it back."""
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def login_required(role=None):
    """Let in only logged-in users and, if a role is given, only that role."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                if request.path.startswith("/api/"):
                    return refuse(401, "log in first")
                return redirect(url_for("login"))
            if role and g.user["role"] != role:
                return refuse(403, f"only for the {role} role")
            return view(*args, **kwargs)
        return wrapped
    return decorator


def create_app(db_path=None, secret_key=None):
    app = Flask(__name__)
    app.secret_key = secret_key or os.environ.get("SECRET_KEY")
    if not app.secret_key:
        raise RuntimeError("Set the SECRET_KEY environment variable (see README.md).")
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
    app.jinja_env.globals["csrf_token"] = csrf_token
    path = str(db_path or os.environ.get("BOOKING_DB", "booking.db"))
    booking.init_db(path)

    def db():
        if "db" not in g:
            g.db = booking.connect(path)
        return g.db

    @app.teardown_appcontext
    def close_db(_error):
        if "db" in g:
            g.db.close()

    @app.before_request
    def check_csrf():
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return None
        sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
        if not secrets.compare_digest(sent.encode(), session.get("csrf", "").encode()) or not sent:
            return refuse(400, "The page has expired. Reload it and try again.")

    @app.before_request
    def load_user():
        user_id = session.get("user_id")
        g.user = booking.get_user(db(), user_id) if user_id else None

    def start_session(user_id):
        session.clear()  # nothing from before the login survives, including the CSRF token
        session["user_id"] = user_id
        return redirect(url_for("index"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html")
        email = request.form.get("email", "")
        user = auth.check_login(db(), email, request.form.get("password", ""))
        if user is None:
            return render_template("login.html", error="Wrong email or password.", email=email), 401
        return start_session(user["id"])

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "GET":
            return render_template("register.html")
        form = request.form
        name, email = form.get("name", ""), form.get("email", "")
        try:
            # The role is fixed: teachers are added with add_teacher.py.
            user_id = auth.register(
                db(), name, email, form.get("password", ""), "student", "consent" in form
            )
        except auth.InvalidInput as problem:
            error, status = str(problem), 400
        except booking.EmailTaken:
            error, status = "This email is already registered.", 409
        else:
            return start_session(user_id)
        return render_template("register.html", error=error, name=name, email=email), status

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/")
    @login_required()
    def index():
        return render_template("teacher.html" if g.user["role"] == "teacher" else "index.html")

    @app.get("/api/slots")
    @login_required()
    def list_slots():
        return jsonify([dict(row) for row in booking.free_slots(db())])

    @app.post("/api/bookings")
    @login_required("student")
    def create_booking():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            data = {}
        topic = data.get("topic")
        if type(data.get("slot_id")) is not int or not isinstance(topic, str) or not topic.strip():
            return jsonify(error="slot_id and topic are required"), 400
        try:
            new_id = booking.book(db(), data["slot_id"], g.user["id"], topic.strip())
        except booking.SlotTaken:
            return jsonify(error="slot is already booked"), 409
        except booking.NotFound:
            return jsonify(error="unknown slot or student"), 404
        return jsonify(id=new_id), 201

    @app.delete("/api/bookings/<int:booking_id>")
    @login_required("student")
    def cancel_booking(booking_id):
        try:
            booking.cancel(db(), booking_id, g.user["id"])
        except booking.NotFound:
            return jsonify(error="booking not found"), 404
        return "", 204

    return app
