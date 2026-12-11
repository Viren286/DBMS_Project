import hashlib
import hmac
import os
import re

import mysql.connector
import streamlit as st
from mysql.connector import Error

# Database settings come from environment variables so no credentials live in
# the repo. The sidebar login (db_user / db_pass in session state) still
# overrides them, as before.
DB_HOST = os.environ.get("HUSN_DB_HOST", "localhost")
DB_NAME = os.environ.get("HUSN_DB_NAME", "HUSN")

PBKDF2_ITERATIONS = 200_000
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def get_connection():
    user = st.session_state.get("db_user", os.environ.get("HUSN_DB_USER"))
    password = st.session_state.get("db_pass", os.environ.get("HUSN_DB_PASSWORD"))
    if not user:
        st.error(
            "Database credentials are not set. Set HUSN_DB_USER and "
            "HUSN_DB_PASSWORD (see README) and restart the app."
        )
        return None
    try:
        return mysql.connector.connect(
            host=DB_HOST, user=user, password=password or "", database=DB_NAME
        )
    except Error as e:
        st.error(f"Error connecting to MySQL: {e}")
        return None


def hash_password(password: str) -> str:
    """
    Salted PBKDF2-SHA256 hash, stored as 'pbkdf2$<iterations>$<salt>$<hash>'.

    The old scheme was a single unsalted SHA-256, which is fast to brute-force
    and gives identical hashes for identical passwords.
    """
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Check a password against a stored hash (new PBKDF2 or legacy SHA-256)."""
    if not stored:
        return False
    if stored.startswith("pbkdf2$"):
        try:
            _, iterations, salt_hex, hash_hex = stored.split("$")
            digest = hashlib.pbkdf2_hmac(
                "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
            )
        except ValueError:
            return False
        return hmac.compare_digest(digest.hex(), hash_hex)
    # Legacy rows (e.g. the seed data, created with SHA2(..., 256))
    legacy = hashlib.sha256(password.encode()).hexdigest()
    return hmac.compare_digest(legacy, stored.lower())


def is_legacy_hash(stored: str) -> bool:
    return not stored.startswith("pbkdf2$")


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email.strip()))


def validate_password(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one capital letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one numeric character."
    if not re.search(r"[\W_]", password):
        return False, "Password must contain at least one special character."
    return True, "Valid"
