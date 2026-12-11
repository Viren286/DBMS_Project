"""
Tests for password hashing (utils.py) and the login/register page (app.py).

app.py runs against an in-memory SQLite stand-in for MySQL, so no database
server is needed. Run with:  python -m pytest
"""
import hashlib
import os
import sqlite3
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import utils  # noqa: E402
from mysql.connector import IntegrityError  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

LEGACY = hashlib.sha256(b"Pass123@").hexdigest()


def test_new_hashes_are_salted_pbkdf2():
    a, b = utils.hash_password("Pass123@"), utils.hash_password("Pass123@")
    assert a.startswith("pbkdf2$") and a != b
    assert utils.verify_password("Pass123@", a)
    assert not utils.verify_password("wrong", a)


def test_legacy_sha256_hashes_still_verify():
    assert utils.verify_password("Pass123@", LEGACY)
    assert utils.verify_password("Pass123@", LEGACY.upper())
    assert utils.is_legacy_hash(LEGACY)
    assert not utils.verify_password("Pass123@", "")


def test_password_rules():
    assert utils.validate_password("Abcdefg1!")[0]
    assert utils.validate_password("Short1!A")[0]                # exactly 8 chars is allowed
    assert not utils.validate_password("abcdefg1!")[0]          # no capital


# ── app.py with a fake database ───────────────────────────────────────

@pytest.fixture
def db(monkeypatch):
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.execute(
        "CREATE TABLE users (user_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, "
        "password_hash TEXT, age INT, gender TEXT, height REAL, weight REAL, location TEXT, is_admin INT DEFAULT 0)"
    )
    conn.execute(
        "INSERT INTO users (name,email,password_hash,age,gender,height,weight,location) "
        "VALUES ('Viren','viren@gmail.com',?,21,'Male',172.8,68,'Gurugram')", (LEGACY,)
    )
    conn.commit()

    class Cursor:
        def __init__(self, dictionary=False):
            self.c, self.dictionary = conn.cursor(), dictionary

        def execute(self, query, params=()):
            try:
                self.c.execute(query.replace("%s", "?"), params)
            except sqlite3.IntegrityError as e:
                raise IntegrityError(str(e))

        def fetchone(self):
            row = self.c.fetchone()
            if row and self.dictionary:
                return dict(zip([d[0] for d in self.c.description], row))
            return row

        @property
        def lastrowid(self):
            return self.c.lastrowid

    class Connection:
        def cursor(self, dictionary=False):
            return Cursor(dictionary)

        def commit(self):
            conn.commit()

        def close(self):
            pass

    monkeypatch.setattr(utils, "get_connection", lambda: Connection())
    return conn


def run_app():
    return AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=30).run()


def login(at, email, pwd):
    at.text_input[0].input(email)
    at.text_input[1].input(pwd)
    at.button[0].click().run()


def register(at, name, email, location, pwd):
    at.text_input[2].input(name)
    at.text_input[3].input(email)
    at.text_input[4].input(location)
    at.text_input[5].input(pwd)
    at.button[-1].click().run()


def test_legacy_login_upgrades_hash(db):
    at = run_app()
    login(at, " VIREN@gmail.com ", "Pass123@")
    assert not at.exception
    assert at.session_state["logged_in_user_id"] == 1
    stored = db.execute("SELECT password_hash FROM users WHERE user_id = 1").fetchone()[0]
    assert stored.startswith("pbkdf2$")


def test_wrong_password_rejected(db):
    at = run_app()
    login(at, "viren@gmail.com", "nope")
    assert "logged_in_user_id" not in at.session_state
    assert any("Invalid" in e.value for e in at.error)


def test_duplicate_email_any_case(db):
    at = run_app()
    register(at, "Test", "Viren@Gmail.com", "Delhi", "Abcdefg1!")
    assert any("already exists" in e.value for e in at.error)


def test_invalid_email_rejected(db):
    at = run_app()
    register(at, "Test", "not-an-email", "Delhi", "Abcdefg1!")
    assert any("valid email" in e.value for e in at.error)


def test_register_stores_lowercase_email_and_pbkdf2(db):
    at = run_app()
    register(at, "Test", "New@Mail.com", "Delhi", "Abcdefg1!")
    assert not at.exception and at.session_state["user_name"] == "Test"
    email, stored = db.execute("SELECT email, password_hash FROM users WHERE name = 'Test'").fetchone()
    assert email == "new@mail.com" and stored.startswith("pbkdf2$")
