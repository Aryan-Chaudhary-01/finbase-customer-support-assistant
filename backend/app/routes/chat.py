import logging

from fastapi import APIRouter, HTTPException

from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services import assistant, memory

router = APIRouter(prefix="/api")


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        return assistant.ask(request.question, request.conversation_id)
    except Exception:
        logging.getLogger("finbase").exception("chat failed")
        raise HTTPException(503, "The knowledge base is temporarily unavailable. Please try again.")


@router.delete("/chat/{conversation_id}", status_code=204)
def reset(conversation_id: str):
    memory.reset(conversation_id)
