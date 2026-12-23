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
    get_latest_document,
    get_user_preferences,
    save_user_preferences
)
from auth import login_user
from document_processor import extract_text
from document_processor import chunk_text
from embedding_service import generate_embeddings
from vector_store import (
    create_faiss_index,
    add_embeddings,
    save_faiss_index,
    load_faiss_index
)
from rag_pipeline import ask_question

# Page configuration
st.set_page_config(
    page_title="RAGHub",
    page_icon="🤖",
    layout="wide"
)

st.markdown("""
<style>
/* Dark navy sidebar */
[data-testid="stSidebar"] {
    background-color: #172554;
}

/* Sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #C0C0C0;
}
</style>
""", unsafe_allow_html=True)

# Login session state
if "user" not in st.session_state:
    st.session_state.user = None
    
#Initialize RAG session state
if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "faiss_index" not in st.session_state:
    st.session_state.faiss_index = None

if "processed_file" not in st.session_state:
    st.session_state.processed_file = None

if "document_restored" not in st.session_state:
    st.session_state.document_restored = False

if "restore_attempted" not in st.session_state:
    st.session_state.restore_attempted = False


# Login screen
if st.session_state.user is None:

    st.markdown(
        """
        <div style="text-align:center; padding: 35px 10px 20px 10px;">
            <h1 style="color:#5B5FEF;">🤖Welcome to RAGHub!</h1>
            <p style="font-size:17px; color:#64748B;">
                Your AI-powered Knowledge Assistant
            </p>
            <p style="font-size:14px; color:#64748B;">
                Upload documents, explore information, and get
                intelligent answers from your knowledge base.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Login to your account")

    with st.form("login_form"):

        email = st.text_input("Email")

        password = st.text_input("Password", type="password")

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

user_id = st.session_state.user["UserId"]

# Sidebar
with st.sidebar:

    st.title("🤖 RAGHub")

    st.caption("GenAI Knowledge Assistant")

    st.divider()

    page = st.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "📁 My Documents",
        "💬 Ask Questions",
        *(
            ["👥 Admin Portal"]
            if st.session_state.user["RoleName"] == "Admin"
            else []
        )
    ],
    label_visibility="collapsed",
    key="main_navigation"
)

    st.divider()

    st.subheader("Account")

    st.write(f"👤 {st.session_state.user['FullName']}")
    st.caption(st.session_state.user["RoleName"])

if page == "🏠 Dashboard":

    st.divider()

    st.title("Dashboard")
    st.markdown(
        "Manage your AI model settings and preferences."
    )

    with st.container(border=True):
        st.subheader("⚙️ User Preferences")
        st.caption(
            "Choose the language model used to generate your answers."
        )

        # Load logged-in user's preferences
        user_id = st.session_state.user["UserId"]

        try:
            saved_preferences = get_user_preferences(user_id)

            if saved_preferences:
                default_provider = saved_preferences["LLMProvider"]
                default_model = saved_preferences["ModelName"]
            else:
                default_provider = "Gemini"
                default_model = "gemini-3.5-flash-lite"

        except Exception as e:
            st.error(f"Unable to load user preferences: {e}")
            default_provider = "Gemini"
            default_model = "gemini-3.5-flash-lite"

        # LLM Provider and Model selection
        col1, col2 = st.columns(2)

        with col1:
            provider = st.selectbox(
                "LLM Provider",
                ["Gemini"],
                index=0
            )

        with col2:
            model_options = [
                "gemini-3.5-flash-lite"
            ]

            model = st.selectbox(
                "Generation Model",
                model_options,
                index=model_options.index(default_model)
                if default_model in model_options else 0
            )

        if st.button("Save Preferences"):

            try:
                result = save_user_preferences(
                    user_id,
                    provider,
                    model
                )

                if result:
                    st.success("User preferences saved successfully!")

            except Exception as e:
                st.error(f"Unable to save preferences: {e}")

# Restore previously saved document after application restart
if not st.session_state.restore_attempted:

    st.session_state.restore_attempted = True

    try:
        user_id = st.session_state.user["UserId"]

        saved_document = get_latest_document(user_id)

        if saved_document:

            document_id = saved_document["DocumentId"]

            # Retrieve saved chunks from SQL Server
            saved_chunks = get_document_chunks(document_id, user_id)

            if saved_chunks:

                # Load previously saved FAISS index
                index_path = f"vector_indexes/document_{document_id}.faiss"

                index = load_faiss_index(index_path)

                # If saved index is unavailable, regenerate it
                if index is None:

                    embeddings = generate_embeddings(saved_chunks)

                    index = create_faiss_index()

                    add_embeddings(index, embeddings)

                    save_faiss_index(index, index_path)

                # Restore data into Streamlit session
                st.session_state.chunks = saved_chunks
                st.session_state.faiss_index = index
                st.session_state.processed_file = saved_document["FileName"]
                st.session_state.document_restored = True

    except Exception as e:
        st.error(f"Document restoration failed: {e}")


# Document Upload Section
if page == "📁 My Documents":

    st.divider()
    st.subheader("My Documents")

    st.markdown(
        "Upload your PDF or TXT files to build your personal knowledge base."
    )

    with st.container(border=True):

        st.markdown("#### 📤 Upload a Document")

        uploaded_file = st.file_uploader(
            "Choose a PDF or TXT file",
            type=["pdf", "txt"],
            help="Supported formats: PDF and TXT"
        )

        st.caption("Maximum file size: 200 MB")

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

                    # Step 3: Save document metadata
                    document_id = save_document(
                        uploaded_file.name,
                        len(chunks),
                        user_id
                    )

                    # Step 4: Save document chunks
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

                    # Step 8: Save FAISS index
                    index_path = f"vector_indexes/document_{document_id}.faiss"

                    save_faiss_index(index, index_path)

                    # Save RAG data in Streamlit session
                    st.session_state.chunks = chunks
                    st.session_state.faiss_index = index
                    st.session_state.processed_file = uploaded_file.name
                    st.session_state.document_restored = False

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

    # Previously restored document information
    if st.session_state.document_restored:
        st.divider()
        st.subheader("Previously Saved Document")

        with st.container(border=True):
            st.success(
                f"Previously saved document restored: "
                f"{st.session_state.processed_file}"
            )

            st.write("Total chunks restored:", len(st.session_state.chunks))

            if st.session_state.faiss_index is not None:
                st.write(
                    "Vectors restored:",
                    st.session_state.faiss_index.ntotal
                )

# Question and Answer section
if page == "💬 Ask Questions":

    st.divider()

    st.subheader("Ask your Documents")

    st.markdown(
        "Ask questions and get answers based on your uploaded documents."
    )

    with st.container(border=True):

        question = st.text_input(
            "What would you like to know?",
            placeholder="Example: Explain the types of computing..."
        )

        submit_question = st.button(
            "Generate Answer",
            type="primary",
            use_container_width=True
        )

    if submit_question:

        if not question.strip():
            st.warning("Please enter a question.")

        elif st.session_state.faiss_index is None:
            st.warning("Please upload and process a document first.")

        else:
            try:
                preferences = get_user_preferences(user_id)

                model_name = (
                    preferences["ModelName"]
                    if preferences
                    else "gemini-3.5-flash-lite"
                )

                result = ask_question(
                    st.session_state.faiss_index,
                    question,
                    st.session_state.chunks,
                    model_name=model_name,
                    top_k=3
                )

                st.subheader("Generated Answer")
                st.write(result["answer"])

            except Exception as e:
                st.error(f"Unable to generate answer: {e}")


# Admin Portal section
if (
    st.session_state.user["RoleName"] == "Admin"
    and page == "👥 Admin Portal"
):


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

# Sidebar Logout
with st.sidebar:

    st.divider()

    if st.button(
    "🚪 Logout",
    use_container_width=True,
    key="sidebar_logout"
    ):
        st.session_state.user = None
        st.session_state.restore_attempted = False
        st.session_state.chunks = []
        st.session_state.faiss_index = None
        st.session_state.processed_file = None
        st.session_state.document_restored = False

        st.rerun()

