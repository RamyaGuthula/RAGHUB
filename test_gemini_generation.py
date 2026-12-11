
from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key is missing.")

client = genai.Client(api_key=api_key)

try:
    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input="Explain KNN in machine learning in simple words.",
        store=False
    )

    print("Gemini text generation successful!")
    print("\nGenerated Answer:")
    print(interaction.output_text)

except Exception as error:
    print("Gemini text generation failed.")
    print("Error type:", type(error).__name__)
    print("Error:", error)

finally:
    client.close()
