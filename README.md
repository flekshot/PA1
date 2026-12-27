# Consultation Booking System

Students book consultation slots that teachers publish. Done so far: the PA2 proof of concept and login (T1).

## Run

```
pip install -r requirements.txt
python seed.py
```

`seed.py` prints a random password for the demo student and teacher. Write it down.
If you have a `booking.db` from the proof of concept, delete it first: the `users` table has changed.

Set the key that signs the session cookie, then start the site (PowerShell):

```
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python -m flask --app app.web run
```

On Linux or macOS the first line is `export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")`.
A new key logs everyone out. Never commit the key.

Open http://127.0.0.1:5000. Students register on the site; add a teacher with `python add_teacher.py`.

## Test

```
python -m pytest
python -m tests.measure_race
```

The second command repeats the 50-student race 20 times with and without the unique index.

## Limits of this version

- Slots, reminders and export have no pages yet.
- Not ready for public deployment: no HTTPS setup (T8), no limit on login attempts, no email confirmation or password reset.

## Documents

- `docs/SRS.md`, `docs/backlog.csv`: requirements and backlog
- `docs/diagrams`: sources (`.dot` for Graphviz, `.mmd` for Mermaid) and PNG exports
- `docs/adr`: architecture decisions
- `docs/mockups`: screen mockups
- `docs/verification-plan.md`, `docs/project-plan.md`, `docs/risk-register.md`
- `docs/supervisor-feedback.md`, `docs/ai-log.md`
