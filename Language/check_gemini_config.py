from dotenv import load_dotenv
import os
from google import genai


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
print("Loaded key:", bool(API_KEY))

if not API_KEY:
    raise ValueError("No Gemini API key found. Check .env in project folder.")

client = genai.Client(api_key=API_KEY)
