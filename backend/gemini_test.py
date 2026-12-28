
import os
from dotenv import load_dotenv
from google import genai

# Load the API key from .env
load_dotenv()

# Get the API key
api_key = os.getenv("GEMINI_API_KEY")

# Check whether the key exists
if not api_key:
    print("API key not found!")
    exit()

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send a message to Gemini
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Explain the main function of the human heart in 2 sentences."
)

# Display Gemini's response
print(response.text)
