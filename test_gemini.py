
from dotenv import load_dotenv
from google import genai
import os

# Load API key from .env
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key or api_key == "your_api_key_here":
    print("Gemini API key is missing or still a placeholder.")

else:
    client = genai.Client(api_key=api_key)

    try:
        models = list(client.models.list())

        print("Gemini API connected successfully!")

        print("\nAvailable models (first five):")

        for model in models[:5]:
            print(model.name)

        print("\nAvailable embedding models:")

        for model in models:
            if "embed" in model.name.lower():
                print(model.name)

    except Exception as error:
        print("Gemini connection failed.")
        print("Error type:", type(error).__name__)

    finally:
        client.close()
