
import streamlit as st
import os
from database import (
    get_users,
    add_user,
    update_user,
    deactivate_user,
    activate_user,
    save_document,
    save_document_chunks,
    get_document,
    get_document_chunks,
    get_latest_document
)
from auth import login_user
from document_processor import extract_text
from document_processor import chunk_text
from embedding_service import generate_embeddings
from vector_store import create_faiss_index, add_embeddings
from rag_pipeline import ask_question

# Page configuration
st.set_page_config(
    page_title="RAGHub",
    page_icon="🤖",
    layout="wide"
)

# Login session state
if "user" not in st.session_state:
    st.session_state.user = None
    
# RAG session state
if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "faiss_index" not in st.session_state:
    st.session_state.faiss_index = None

if "processed_file" not in st.session_state:
    st.session_state.processed_file = None

if "restore_attempted" not in st.session_state:
    st.session_state.restore_attempted = False

# Login screen
if st.session_state.user is None:

    st.title("RAGHub - GenAI Knowledge Assistant")

    st.subheader("Login")

    with st.form("login_form"):

        email = st.text_input("Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

        if login_button:

            user, message = login_user(email, password)

            if user:
                st.session_state.user = user
                st.success(message)
                st.rerun()

            else:
                st.error(message)

# Stop application access if user is not logged in
if st.session_state.user is None:
    st.stop()

# Display logged-in user
st.write(
    f"Logged in as: {st.session_state.user['FullName']} "
    f"({st.session_state.user['RoleName']})"
)

# Logout
if st.button("Logout"):
    st.session_state.user = None
    st.rerun()

# Application title
st.title("RAGHub - GenAI Knowledge Assistant")
st.write("Welcome to RAGHub!")

# Restore previously saved document after application restart
if not st.session_state.restore_attempted:

    st.session_state.restore_attempted = True

    try:
        saved_document = get_latest_document()

        if saved_document:

            document_id = saved_document["DocumentId"]

            # Retrieve saved chunks from SQL Server
            saved_chunks = get_document_chunks(document_id)

            if saved_chunks:

                # Regenerate embeddings
                embeddings = generate_embeddings(saved_chunks)

                # Rebuild FAISS index
                index = create_faiss_index()

                add_embeddings(index, embeddings)

                # Restore data into Streamlit session
                st.session_state.chunks = saved_chunks
                st.session_state.faiss_index = index
                st.session_state.processed_file = saved_document["FileName"]

                st.success(
                    f"Previously saved document restored: {saved_document['FileName']}"
                )

                st.write("Total chunks restored:", len(saved_chunks))
                st.write("Vectors restored:", index.ntotal)

    except Exception as e:
        st.error(f"Document restoration failed: {e}")

# Document Q&A section
st.subheader("Ask your documents")

# Document Upload
st.subheader("Upload Documents")

uploaded_file = st.file_uploader(
    "Choose a PDF or TXT file",
    type=["pdf", "txt"]
)

if uploaded_file is not None:

    if st.session_state.processed_file != uploaded_file.name:

        os.makedirs("documents", exist_ok=True)

        file_path = os.path.join(
            "documents",
            uploaded_file.name
        )

        with open(file_path, "wb") as file:
            file.write(uploaded_file.getbuffer())

        try:
            # Step 1: Extract document text
            extracted_text = extract_text(file_path)

            if extracted_text.strip():

                # Step 2: Split text into chunks
                chunks = chunk_text(extracted_text)

                # Step 3: Save document metadata in SQL Server
                document_id = save_document(
                    uploaded_file.name,
                    len(chunks)
                )

                # Step 4: Save document chunks in SQL Server
                save_document_chunks(
                    document_id,
                    chunks
                )

                # Step 5: Generate Gemini embeddings
                embeddings = generate_embeddings(chunks)

                # Step 6: Create FAISS index
                index = create_faiss_index()

                # Step 7: Store embeddings
                add_embeddings(index, embeddings)

                # Save RAG data in Streamlit session
                st.session_state.chunks = chunks
                st.session_state.faiss_index = index
                st.session_state.processed_file = uploaded_file.name

                st.success(
                    f"Document processed successfully: {uploaded_file.name}"
                )

                st.write("Total chunks:", len(chunks))
                st.write("Vectors stored:", index.ntotal)

            else:
                st.warning("No readable text found in this document.")

        except Exception as e:
            st.error(f"Document processing failed: {e}")

    else:
        st.info("This document is already processed in this session.")

# Question and Answer section
st.divider()
st.subheader("Ask a Question")

question = st.text_input("Enter your question:")

if st.button("Submit Question"):

    if not question.strip():
        st.warning("Please enter a question.")

    elif st.session_state.faiss_index is None:
        st.warning("Please upload and process a document first.")

    else:
        try:
            result = ask_question(
                st.session_state.faiss_index,
                question,
                st.session_state.chunks,
                top_k=3
            )

            st.subheader("Generated Answer")
            st.write(result["answer"])

        except Exception as e:
            st.error(f"Unable to generate answer: {e}")


# Admin Portal section
if st.session_state.user["RoleName"] == "Admin":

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

    st.divider()

    st.subheader("Update User")

    try:
        users = get_users()

        if users:

            selected_user = st.selectbox(
                "Select User",
                users,
                format_func=lambda user: f"{user['UserId']} - {user['FullName']}"
            )

            with st.form("update_user_form"):

                full_name = st.text_input(
                    "Full Name",
                    value=selected_user["FullName"]
                )

                email = st.text_input(
                    "Email Address",
                    value=selected_user["Email"]
                )

                submit = st.form_submit_button("Update User")

                if submit:

                    if not full_name or not email:
                        st.warning("Please enter both name and email.")

                    else:
                        try:
                            result = update_user(
                                selected_user["UserId"],
                                full_name,
                                email
                            )

                            if result > 0:
                                st.success("User updated successfully!")
                            else:
                                st.warning("No user record was updated.")

                        except Exception as e:
                            st.error(f"Unable to update user: {e}")

        else:
            st.info("No users available to update.")

    except Exception as e:
        st.error(f"Database error: {e}")

    st.divider()
    st.subheader("Deactivate User")

    try:
        users = get_users()

        active_users = [
            user for user in users
            if user["IsActive"]
        ]

        if active_users:
            selected_user = st.selectbox(
                "Select User to Deactivate",
                active_users,
                format_func=lambda user: f"{user['UserId']} - {user['FullName']}",
                key="deactivate_user_select"
            )

            if st.button("Deactivate User"):
                try:
                    result = deactivate_user(selected_user["UserId"])

                    if result > 0:
                        st.success("User deactivated successfully!")
                    else:
                        st.warning("No user record was updated.")

                except Exception as e:
                    st.error(f"Unable to deactivate user: {e}")

        else:
            st.info("No active users available.")

    except Exception as e:
        st.error(f"Database error: {e}")

    st.divider()
    st.subheader("Activate User")

    try:
        users = get_users()

        inactive_users = [
            user for user in users
            if not user["IsActive"]
        ]

        if inactive_users:
            selected_user = st.selectbox(
                "Select User to Activate",
                inactive_users,
                format_func=lambda user: f"{user['UserId']} - {user['FullName']}",
                key="activate_user_select"
            )

            if st.button("Activate User"):
                try:
                    result = activate_user(selected_user["UserId"])

                    if result > 0:
                        st.success("User activated successfully!")
                    else:
                        st.warning("No user record was updated.")

                except Exception as e:
                    st.error(f"Unable to activate user: {e}")

        else:
            st.info("No inactive users available.")

    except Exception as e:
        st.error(f"Database error: {e}")