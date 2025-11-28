import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-demo")
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "vectorstore")
    