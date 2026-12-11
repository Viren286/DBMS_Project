import streamlit as st
from mysql.connector import IntegrityError

from utils import (
    get_connection,
    hash_password,
    is_legacy_hash,
    is_valid_email,
    normalize_email,
    validate_password,
    verify_password,
)

st.set_page_config(page_title="HUSN - Login", layout="centered", page_icon="💪")
st.title("💪 Welcome to HUSN")

# Guard if already logged in
if 'logged_in_user_id' in st.session_state:
    st.success(f"Welcome back, {st.session_state.get('user_name', 'User')}! Use the sidebar navigation on the left to access your personalized Dashboard and Workouts.")
    if st.button("Logout"):
        for key in ('logged_in_user_id', 'user_name', 'is_admin'):
            st.session_state.pop(key, None)
        st.rerun()
    st.stop()

tab1, tab2 = st.tabs(["Login", "Register"])

with tab1:
    st.subheader("Login to your account")
    with st.form("login_form"):
        email = st.text_input("Email")
        pwd = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

        if submitted:
            conn = get_connection()
            if conn:
                try:
                    cursor = conn.cursor(dictionary=True)
                    cursor.execute(
                        "SELECT user_id, name, is_admin, password_hash FROM users WHERE email = %s",
                        (normalize_email(email),),
                    )
                    user = cursor.fetchone()
                    if user and verify_password(pwd, user['password_hash']):
                        # Upgrade old unsalted SHA-256 hashes on successful login
                        if is_legacy_hash(user['password_hash']):
                            cursor.execute(
                                "UPDATE users SET password_hash = %s WHERE user_id = %s",
                                (hash_password(pwd), user['user_id']),
                            )
                            conn.commit()
                        st.session_state['logged_in_user_id'] = user['user_id']
                        st.session_state['user_name'] = user['name']
                        st.session_state['is_admin'] = bool(user['is_admin'])
                        st.success("Successfully logged in!")
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")
                finally:
                    conn.close()

with tab2:
    st.subheader("Create a new account")
    r_name = st.text_input("Name")
    r_email = st.text_input("Email")
    r_age = st.number_input("Age", min_value=10, max_value=100, step=1)
    r_gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    r_height = st.number_input("Height (cm)", min_value=100.0, max_value=300.0, step=0.1)
    r_weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, step=0.1)
    r_location = st.text_input("Location")
    
    st.markdown("---")
    show_pwd = st.checkbox("Show Password while typing")
    r_pwd = st.text_input("New Password", type="default" if show_pwd else "password")

    if st.button("Register"):
        is_valid, msg = validate_password(r_pwd)
        if not (r_name.strip() and r_email.strip() and r_location.strip()):
            st.warning("Please fill all fields before registering.")
        elif not is_valid_email(r_email):
            st.error("Please enter a valid email address.")
        elif not is_valid:
            st.error(msg)
        else:
            conn = get_connection()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO users (name, email, password_hash, age, gender, height, weight, location)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (r_name.strip(), normalize_email(r_email), hash_password(r_pwd), int(r_age),
                          r_gender, float(r_height), float(r_weight), r_location.strip()))
                    conn.commit()
                    st.session_state['logged_in_user_id'] = cursor.lastrowid
                    st.session_state['user_name'] = r_name.strip()
                    st.session_state['is_admin'] = False
                    st.success(f"Welcome {r_name.strip()}! You are now logged in.")
                    st.rerun()
                except IntegrityError:
                    st.error("An account with this email already exists. Try logging in.")
                except Exception as e:
                    st.error(f"Registration failed: {e}")
                finally:
                    conn.close()
