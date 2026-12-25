# RAGHub – GenAI Knowledge Assistant

RAGHub is a Retrieval-Augmented Generation (RAG) based knowledge assistant that allows users to upload documents and ask questions based on their content.

The application uses Google's Gemini API to generate contextual answers using information retrieved from uploaded documents.

## Features

- User authentication and login
- Admin and user access management
- PDF document upload and processing
- Text extraction and chunking
- Embedding generation
- FAISS-based vector search
- Retrieval-Augmented Generation (RAG)
- Gemini-powered question answering
- User-specific document access
- Streamlit-based interactive interface
- SQL Server database integration

## Technology Stack

| Component            | Technology |

| Programming Language | Python |
| Frontend             | Streamlit |
| LLM                  | Google Gemini |
| Embeddings           | Gemini Embedding API |
| Vector Database      | FAISS |
| Database             | Microsoft SQL Server |
| Authentication       | Bcrypt |
| PDF Processing       | PyPDF |
| Version Control      | Git and GitHub |

## Application Architecture

1. User logs into the application.
2. User uploads a PDF document.
3. The document processor extracts text.
4. Extracted text is divided into smaller chunks.
5. Embeddings are generated for the chunks.
6. FAISS stores and searches the document vectors.
7. Relevant chunks are retrieved when a user asks a question.
8. Gemini generates an answer using the retrieved context.
9. The answer is displayed in the Streamlit interface.

## Project Structure

RAGHUB/
│
├── app.py
├── auth.py
├── database.py
├── document_processor.py
├── embedding_service.py
├── rag_pipeline.py
├── vector_store.py
├── requirements.txt
│
├── test_db.py
├── test_login.py
├── test_chunking.py
├── test_embeddings.py
├── test_embedding_service.py
├── test_gemini.py
├── test_gemini_generation.py
├── test_rag_pipeline.py
├── test_rag_storage.py
├── test_vector_search.py
├── test_vector_store.py
└── test_env.py


## Local Installation

### 1. Clone the repository
git clone https://github.com/RamyaGuthula/RAGHUB.git
cd RAGHUB

### 2. Create a virtual environment
python -m venv .venv

### 3. Activate the environment

Windows PowerShell:

.venv\Scripts\Activate.ps1

### 4. Install dependencies

pip install -r requirements.txt

### 5. Configure environment variables

Create a `.env` file and configure the required Gemini API key and database connection settings.

Do not commit API keys, passwords, or other secrets to GitHub.

### 6. Run the application

streamlit run app.py

## AWS Deployment Roadmap

The project is being prepared for AWS deployment using:

- Amazon EC2: Host the Streamlit application.
- Amazon S3:Store documents and backups.
- AWS IAM:Manage secure access to AWS resources.
- Amazon CloudWatch:Monitor application logs and infrastructure.
- AWS Budgets: Monitor deployment costs. Configured a $5 monthly budget with 50%, 80%, and 100% cost alerts to monitor AWS     deployment expenses as of now (23/12/2026).

## Current Deployment Status

- [x] GitHub repository created
- [x] Streamlit application developed
- [x] RAG pipeline implemented
- [x] EC2 instance launched
- [x] Project copied to EC2
- [ ] Python environment configured on EC2
- [ ] Database connectivity configured for AWS
- [ ] Gemini API credentials configured securely
- [ ] Application deployed and tested on EC2
- [ ] S3 integration
- [ ] IAM role configuration
- [ ] CloudWatch monitoring

## Future Enhancements

- AWS-based document storage
- Automated vector index backups
- Production deployment with HTTPS
- Improved monitoring and logging
- Scalable cloud infrastructure

---

**Project:** RAGHub – GenAI Knowledge Assistant  
**Repository:** https://github.com/RamyaGuthula/RAGHUB