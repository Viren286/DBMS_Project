import streamlit as st
from utils import get_connection, hash_password, validate_password

st.set_page_config(page_title="HUSN - Login", layout="centered", page_icon="💪")
st.title("💪 Welcome to HUSN")

# Guard if already logged in
if 'logged_in_user_id' in st.session_state:
    st.success(f"Welcome back, {st.session_state.get('user_name', 'User')}! Use the sidebar navigation on the left to access your personalized Dashboard and Workouts.")
    if st.button("Logout"):
        del st.session_state['logged_in_user_id']
        del st.session_state['user_name']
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
                cursor = conn.cursor(dictionary=True)
                pwd_hash = hash_password(pwd)
                cursor.execute("SELECT user_id, name, is_admin FROM users WHERE email = %s AND password_hash = %s", (email, pwd_hash))
                user = cursor.fetchone()
                if user:
                    st.session_state['logged_in_user_id'] = user['user_id']
                    st.session_state['user_name'] = user['name']
                    st.session_state['is_admin'] = bool(user['is_admin'])
                    st.success("Successfully logged in!")
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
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
        if not is_valid:
            st.error(msg)
        elif r_name and r_email and r_location:
            conn = get_connection()
            if conn:
                cursor = conn.cursor()
                pwd_hash = hash_password(r_pwd)
                try:
                    cursor.execute("""
                        INSERT INTO users (name, email, password_hash, age, gender, height, weight, location)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (r_name, r_email, pwd_hash, int(r_age), r_gender, float(r_height), float(r_weight), r_location))
                    conn.commit()
                    st.session_state['logged_in_user_id'] = cursor.lastrowid
                    st.session_state['user_name'] = r_name
                    st.session_state['is_admin'] = False
                    st.success(f"Welcome {r_name}! You are now logged in.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Registration failed: {e}. Email might already be taken.")
                conn.close()
        else:
            st.warning("Please fill all fields before registering.")
