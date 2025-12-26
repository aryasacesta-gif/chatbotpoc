import os
from dotenv import load_dotenv
load_dotenv()
key = os.getenv("OPENAI_API_KEY")
print(f"Key length: {len(key) if key else 'None'}")
print(f"Key starts with: {key[:10] if key else 'None'}")
