
from dotenv import load_dotenv
from google import genai
from embedding_service import generate_embeddings
from vector_store import search_embeddings

import os

load_dotenv()

GENERATION_MODEL = "gemini-3.5-flash-lite"
SIMILARITY_THRESHOLD = 0.60

def generate_answer(question, retrieved_chunks):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    context = "\n\n".join(retrieved_chunks)

    prompt = f"""
You are a helpful document-based AI assistant.

Answer the user's question using only the information
provided in the document context below.

If the answer is not available in the context,
clearly say that the uploaded documents do not contain
enough information to answer the question.

Document Context:
{context}

User Question:
{question}

Provide a clear and simple answer.
"""

    client = genai.Client(api_key=api_key)

    try:
        interaction = client.interactions.create(
            model=GENERATION_MODEL,
            input=prompt,
            store=False
        )

        return interaction.output_text

    finally:
        client.close()


def retrieve_relevant_chunks(
    index,
    question,
    chunks,
    top_k=3,
    similarity_threshold=SIMILARITY_THRESHOLD
):

    # Step 1: Generate embedding for the question
    question_embedding = generate_embeddings([question])

    # Step 2: Search FAISS using cosine similarity
    similarities, indices = search_embeddings(
        index,
        question_embedding,
        top_k=top_k
    )

    # Step 3: Retrieve only sufficiently relevant chunks
    retrieved_chunks = []

    for similarity, position in zip(
        similarities[0],
        indices[0]
    ):

        if position == -1:
            continue

        if similarity >= similarity_threshold:
            retrieved_chunks.append(chunks[position])

    return retrieved_chunks


def ask_question(index, question, chunks, top_k=3):

    # Step 1: Retrieve relevant document chunks
    retrieved_chunks = retrieve_relevant_chunks(
        index,
        question,
        chunks,
        top_k
    )

    if not retrieved_chunks:
        return {
            "answer": "No relevant information was found in the uploaded documents.",
            "sources": []
        }

    # Step 2: Generate an answer using retrieved context
    answer = generate_answer(
        question,
        retrieved_chunks
    )

    return {
        "answer": answer,
        "sources": retrieved_chunks
    }
