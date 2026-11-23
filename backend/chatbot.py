
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing.")

client = genai.Client(
    api_key=api_key,
    http_options=types.HttpOptions(timeout=120000)
)


def get_ai_response(question):

    for attempt in range(3):

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=question
            )

            return response.text or "No response received."

        except Exception as error:

            print("Gemini API Error:", repr(error))

            if attempt < 2:
                print("Retrying in 5 seconds...")
                time.sleep(5)

            else:
                return "Gemini is temporarily unavailable. Please try again later."
