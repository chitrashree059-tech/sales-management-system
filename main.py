import streamlit as st

import psycopg2

import pandas as pd

st.set_page_config(
     page_title="Sales Intelligence Hub",
     layout="centered"
)

# ==============================
# Database Connection
# ==============================

connection = psycopg2.connect(

    host="localhost",
     database="my_sales_mg",
     user="postgres",
    password="1234",
    port="5432"
)

cursor = connection.cursor()

# ==============================
# Login Page
# ==============================

st.title("🔐 Sales Intelligence Hub")

st.subheader("Login")

username = st.text_input(
    "Username"
)

password = st.text_input(
    "Password",
     type="password"
)

if st.button("Login"):

    query = """
    SELECT role, branch_id
    FROM users
    WHERE username=%s
    AND password=%s
    """

    cursor.execute(query, (username, password))

    result = cursor.fetchone()

    if result is not None:

        role = result[0]
        branch_id = result[1]

        st.session_state.logged_in = True
        st.session_state.role = role
        st.session_state.branch_id = branch_id

        st.write(st.session_state)

        if role == "Admin":
            st.switch_page("pages/admin.py")

        elif role == "Super Admin":
            st.switch_page("pages/super_admin.py")

    else:
        st.error("❌ Invalid Username or Password")