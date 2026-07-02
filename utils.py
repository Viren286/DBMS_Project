import streamlit as st
import mysql.connector
from mysql.connector import Error
import hashlib
import re

def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user=st.session_state.get('db_user', 'imongi'),
            password=st.session_state.get('db_pass', 'Pass123@'),
            database="HUSN"
        )
        return connection
    except Error as e:
        st.error(f"Error connecting to MySQL: {e}")
        return None

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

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
