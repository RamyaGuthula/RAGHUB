
import streamlit as st
from database import get_users, add_user

# Page configuration
st.set_page_config(
    page_title="RAGHub",
    page_icon="🤖",
    layout="wide"
)

# Application title
st.title("RAGHub - GenAI Knowledge Assistant")
st.write("Welcome to RAGHub!")

# Document Q&A section
st.subheader("Ask your documents")

question = st.text_input("Enter your question:")

if st.button("Submit"):
    if question:
        st.success(f"You entered: {question}")
    else:
        st.warning("Please enter your question.")

# Admin Portal section
st.divider()

st.subheader("Admin Portal")
st.write("User Management")

if st.button("View Users"):
    try:
        users = get_users()

        if users:
            st.success("Users retrieved successfully!")

            st.dataframe(
                users,
                use_container_width=True
            )
        else:
            st.info("No users found.")

    except Exception as e:
        st.error(f"Database error: {e}")

st.divider()

st.subheader("Add New User")

with st.form("add_user_form"):

    full_name = st.text_input("Full Name")
    email = st.text_input("Email Address")

    submit = st.form_submit_button("Add User")

    if submit:

        if not full_name or not email:
            st.warning("Please enter both name and email.")

        else:
            try:
                add_user(full_name, email)

                st.success("User added successfully!")

            except Exception as e:
                st.error(f"Unable to add user: {e}")