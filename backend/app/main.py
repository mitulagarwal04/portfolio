from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class Query(BaseModel):
    question: str

@router.get("/")
def home():
    return {"message": "Super Mitul Bros Backend Running 🎮"}

@router.post("/ask")
def ask_llm(data: Query):
    return {"answer": f"Dummy LLM response to: {data.question}"}
