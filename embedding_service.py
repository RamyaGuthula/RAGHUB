from dotenv import load_dotenv
from google import genai
import os
import numpy as np

load_dotenv()

EMBEDDING_MODEL = "gemini-embedding-001"

def generate_embeddings(chunks):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    try:
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=chunks
        )

        embeddings = [
            item.values for item in response.embeddings
        ]

        return np.array(embeddings, dtype="float32")

    finally:
        client.close()