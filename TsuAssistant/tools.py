from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable

import requests
import wikipedia
from langchain.tools import tool

from TsuAssistant.schemas import DestructiveActionResult, Flashcard


@tool
def wikipedia_summary(topic: str) -> str:
    """Get a short Wikipedia explanation for a topic."""

    try:
        return wikipedia.summary(topic, sentences=3, auto_suggest=True)
    except Exception as exc:
        return f"Wikipedia lookup failed: {exc}"


@tool
def dictionary_definition(term: str) -> str:
    """Get a short English definition from the Free Dictionary API."""

    try:
        response = requests.get(
            f"https://api.dictionaryapi.dev/api/v2/entries/en/{term}",
            timeout=8,
        )
        response.raise_for_status()
        data = response.json()
        meanings = data[0].get("meanings", [])
        if not meanings:
            return "No dictionary definition found."
        definitions = meanings[0].get("definitions", [])
        if not definitions:
            return "No dictionary definition found."
        return definitions[0].get("definition", "No dictionary definition found.")
    except Exception as exc:
        return f"Dictionary lookup failed: {exc}"


@dataclass
class StudySessionStore:
    """Small in-memory store for demo flashcards, weak topics, and history."""

    flashcards: dict[str, Flashcard] = field(default_factory=dict)
    weak_topics: dict[str, int] = field(default_factory=dict)
    history: list[str] = field(default_factory=list)

    def add_history(self, message: str) -> None:
        timestamp = datetime.now().isoformat(timespec="seconds")
        self.history.append(f"{timestamp} - {message}")

    def add_flashcard(self, topic: str, front: str, back: str) -> Flashcard:
        card = Flashcard(id=str(uuid.uuid4())[:8], topic=topic, front=front, back=back)
        self.flashcards[card.id] = card
        return card

    def mark_weak_topic(self, topic: str) -> None:
        self.weak_topics[topic] = self.weak_topics.get(topic, 0) + 1

    def delete_flashcard(
        self,
        flashcard_id: str,
        approval_callback: Callable[[str], bool],
    ) -> DestructiveActionResult:
        message = f"Delete flashcard '{flashcard_id}'?"
        if not approval_callback(message):
            return DestructiveActionResult(
                action="delete_flashcard",
                approved=False,
                message="Deletion cancelled by human reviewer.",
            )
        if flashcard_id not in self.flashcards:
            return DestructiveActionResult(
                action="delete_flashcard",
                approved=True,
                message="Approved, but flashcard was not found.",
            )
        del self.flashcards[flashcard_id]
        return DestructiveActionResult(
            action="delete_flashcard",
            approved=True,
            message=f"Flashcard {flashcard_id} deleted.",
        )

    def clear_history(
        self, approval_callback: Callable[[str], bool]
    ) -> DestructiveActionResult:
        if not approval_callback("Clear all TsuAssistant study history?"):
            return DestructiveActionResult(
                action="clear_history",
                approved=False,
                message="Clear history cancelled by human reviewer.",
            )
        self.history.clear()
        return DestructiveActionResult(
            action="clear_history",
            approved=True,
            message="Study history cleared.",
        )


def console_approval(message: str) -> bool:
    """Human-in-the-loop approval for destructive actions."""

    answer = input(f"HUMAN APPROVAL REQUIRED: {message} Type YES to approve: ")
    return answer.strip() == "YES"
