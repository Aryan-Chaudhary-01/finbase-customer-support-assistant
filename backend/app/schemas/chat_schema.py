from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    question: str = Field(..., max_length=500)
    conversation_id: str = Field("default", min_length=1, max_length=64)

    @field_validator("question")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Please type a question.")
        return value


class Source(BaseModel):
    document: str
    title: str
    section: str
    page: int
    excerpt: str
    relevance: float


class Relevance(BaseModel):
    similarity: float
    coverage: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    grounded: bool
    mode: str
    standalone_question: str
    relevance: Relevance
