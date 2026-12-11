from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

try:
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents="RAGHub is a GenAI Knowledge Assistant."
    )

    embedding = response.embeddings[0].values

    print("Embedding generated successfully!")
    print("Vector dimensions:", len(embedding))
    print("First five values:", embedding[:5])

except Exception as error:
    print("Embedding generation failed.")
    print("Error type:", type(error).__name__)
    print("Error:", error)

finally:
    client.close()