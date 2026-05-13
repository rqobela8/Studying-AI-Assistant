from typing import Literal

from pydantic import BaseModel, Field


Intent = Literal[
    "answer",
    "summary",
    "quiz",
    "flashcards",
    "external_explanation",
    "delete_flashcard",
    "clear_history",
]


class IntentDecision(BaseModel):
    """Structured routing decision for the graph."""

    intent: Intent
    topic: str = Field(description="Main topic or target of the student request.")
    reason: str = Field(description="Short reason for the routing choice.")


class SourceCitation(BaseModel):
    source: str
    page: int | None = None
    excerpt: str


class StudyAnswer(BaseModel):
    answer: str
    confidence: Literal["low", "medium", "high"]
    sources: list[SourceCitation] = Field(default_factory=list)
    suggested_next_steps: list[str] = Field(default_factory=list)


class QuizQuestion(BaseModel):
    question: str
    choices: list[str] = Field(min_length=2)
    correct_answer: str
    explanation: str


class Quiz(BaseModel):
    topic: str
    questions: list[QuizQuestion]


class Flashcard(BaseModel):
    id: str
    topic: str
    front: str
    back: str


class FlashcardSet(BaseModel):
    topic: str
    flashcards: list[Flashcard]


class Summary(BaseModel):
    topic: str
    summary: str
    key_points: list[str]


class ExternalExplanation(BaseModel):
    topic: str
    wikipedia_summary: str
    dictionary_definition: str
    note: str


class DestructiveActionResult(BaseModel):
    action: str
    approved: bool
    message: str
