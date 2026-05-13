from __future__ import annotations

from typing import Any, Callable, TypedDict

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from TsuAssistant.config import settings
from TsuAssistant.schemas import (
    DestructiveActionResult,
    ExternalExplanation,
    FlashcardSet,
    IntentDecision,
    Quiz,
    StudyAnswer,
    Summary,
)
from TsuAssistant.tools import (
    StudySessionStore,
    console_approval,
    dictionary_definition,
    wikipedia_summary,
)
from TsuAssistant.vector_store import get_retriever


class TsuAssistantState(TypedDict, total=False):
    """LangGraph state shared by all nodes."""

    user_input: str
    intent: IntentDecision
    retrieved_context: str
    retrieved_sources: list[dict[str, Any]]
    response: dict[str, Any]
    history: list[str]
    weak_topics: dict[str, int]
    flashcards: list[dict[str, Any]]


def _llm() -> ChatOpenAI:
    return ChatOpenAI(model=settings.openai_model, temperature=0.2)


def _format_docs(docs) -> tuple[str, list[dict[str, Any]]]:
    context_parts: list[str] = []
    sources: list[dict[str, Any]] = []

    for idx, doc in enumerate(docs, start=1):
        source = doc.metadata.get("file_name") or doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page")
        excerpt = doc.page_content[:450].replace("\n", " ")
        context_parts.append(f"[Source {idx}: {source}, page {page}]\n{doc.page_content}")
        sources.append({"source": source, "page": page, "excerpt": excerpt})

    return "\n\n".join(context_parts), sources


def build_graph(
    store: StudySessionStore | None = None,
    approval_callback: Callable[[str], bool] | None = None,
):
    """Build and compile the TsuAssistant LangGraph application."""

    store = store or StudySessionStore()
    approval_callback = approval_callback or console_approval
    llm = _llm()

    def remember(state: TsuAssistantState, message: str) -> list[str]:
        history = list(state.get("history", []))
        history.append(message)
        store.add_history(message)
        return history

    def classify_intent(state: TsuAssistantState) -> TsuAssistantState:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You route student exam-preparation requests. "
                    "Choose the best intent from the schema.",
                ),
                ("human", "{question}"),
            ]
        )
        chain = prompt | llm.with_structured_output(IntentDecision)
        decision = chain.invoke({"question": state["user_input"]})
        history = remember(state, f"User asked: {state['user_input']}")
        return {"intent": decision, "history": history}

    def retrieve_context(state: TsuAssistantState) -> TsuAssistantState:
        query = state["user_input"]
        docs = get_retriever(k=4).invoke(query)
        context, sources = _format_docs(docs)
        return {"retrieved_context": context, "retrieved_sources": sources}

    def rag_answer(state: TsuAssistantState) -> TsuAssistantState:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are TsuAssistant, an exam-preparation assistant. "
                    "Answer using the course context first. If the context is missing, "
                    "say so clearly and give a cautious general study suggestion. "
                    "Return structured output.",
                ),
                (
                    "human",
                    "Conversation history: {history}\n\n"
                    "Question: {question}\n\nCourse context:\n{context}\n\nSources: {sources}",
                ),
            ]
        )
        chain = prompt | llm.with_structured_output(StudyAnswer)
        result = chain.invoke(
            {
                "question": state["user_input"],
                "context": state.get("retrieved_context", ""),
                "sources": state.get("retrieved_sources", []),
                "history": state.get("history", []),
            }
        )
        history = remember(state, f"Answered question about {state['intent'].topic}")
        return {"response": result.model_dump(), "history": history}

    def summarize_material(state: TsuAssistantState) -> TsuAssistantState:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Summarize course material for exam preparation. "
                    "Use only the retrieved course context. Return structured output.",
                ),
                ("human", "Topic: {topic}\n\nCourse context:\n{context}"),
            ]
        )
        chain = prompt | llm.with_structured_output(Summary)
        result = chain.invoke(
            {
                "topic": state["intent"].topic,
                "context": state.get("retrieved_context", ""),
            }
        )
        history = remember(state, f"Created summary for {result.topic}")
        return {"response": result.model_dump(), "history": history}

    def generate_quiz(state: TsuAssistantState) -> TsuAssistantState:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Create 5 multiple-choice exam practice questions from the course context. "
                    "Return structured output.",
                ),
                ("human", "Topic: {topic}\n\nCourse context:\n{context}"),
            ]
        )
        chain = prompt | llm.with_structured_output(Quiz)
        result = chain.invoke(
            {
                "topic": state["intent"].topic,
                "context": state.get("retrieved_context", ""),
            }
        )
        store.mark_weak_topic(result.topic)
        history = remember(state, f"Generated quiz for {result.topic}")
        return {
            "response": result.model_dump(),
            "weak_topics": store.weak_topics,
            "history": history,
        }

    def generate_flashcards(state: TsuAssistantState) -> TsuAssistantState:
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Create 5 concise flashcards from the course context. "
                    "Use short fronts and useful answer backs. Return structured output.",
                ),
                ("human", "Topic: {topic}\n\nCourse context:\n{context}"),
            ]
        )
        chain = prompt | llm.with_structured_output(FlashcardSet)
        result = chain.invoke(
            {
                "topic": state["intent"].topic,
                "context": state.get("retrieved_context", ""),
            }
        )
        saved_cards = []
        for card in result.flashcards:
            saved = store.add_flashcard(card.topic, card.front, card.back)
            saved_cards.append(saved)
        saved_set = FlashcardSet(topic=result.topic, flashcards=saved_cards)
        store.mark_weak_topic(result.topic)
        history = remember(state, f"Generated flashcards for {result.topic}")
        return {
            "response": saved_set.model_dump(),
            "flashcards": [card.model_dump() for card in store.flashcards.values()],
            "weak_topics": store.weak_topics,
            "history": history,
        }

    def external_explanation(state: TsuAssistantState) -> TsuAssistantState:
        topic = state["intent"].topic
        wiki = wikipedia_summary.invoke(topic)
        definition = dictionary_definition.invoke(topic.split()[0])
        result = ExternalExplanation(
            topic=topic,
            wikipedia_summary=wiki,
            dictionary_definition=definition,
            note=(
                "External explanation only. Use your uploaded course materials as the "
                "source of truth for exam answers."
            ),
        )
        history = remember(state, f"Used external tools for {topic}")
        return {"response": result.model_dump(), "history": history}

    def destructive_action(state: TsuAssistantState) -> TsuAssistantState:
        intent = state["intent"].intent
        topic = state["intent"].topic
        if intent == "clear_history":
            result = store.clear_history(approval_callback)
        else:
            result = store.delete_flashcard(topic, approval_callback)

        if not isinstance(result, DestructiveActionResult):
            result = DestructiveActionResult(
                action=intent, approved=False, message="Action did not complete."
            )
        return {
            "response": result.model_dump(),
            "history": store.history,
            "flashcards": [card.model_dump() for card in store.flashcards.values()],
        }

    def route_by_intent(state: TsuAssistantState) -> str:
        intent = state["intent"].intent
        if intent in {"answer", "summary", "quiz", "flashcards"}:
            return "retrieve_context"
        if intent == "external_explanation":
            return "external_explanation"
        return "destructive_action"

    def route_after_retrieval(state: TsuAssistantState) -> str:
        intent = state["intent"].intent
        if intent == "summary":
            return "summarize_material"
        if intent == "quiz":
            return "generate_quiz"
        if intent == "flashcards":
            return "generate_flashcards"
        return "rag_answer"

    graph = StateGraph(TsuAssistantState)
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("retrieve_context", retrieve_context)
    graph.add_node("rag_answer", rag_answer)
    graph.add_node("summarize_material", summarize_material)
    graph.add_node("generate_quiz", generate_quiz)
    graph.add_node("generate_flashcards", generate_flashcards)
    graph.add_node("external_explanation", external_explanation)
    graph.add_node("destructive_action", destructive_action)

    graph.set_entry_point("classify_intent")
    graph.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "retrieve_context": "retrieve_context",
            "external_explanation": "external_explanation",
            "destructive_action": "destructive_action",
        },
    )
    graph.add_conditional_edges(
        "retrieve_context",
        route_after_retrieval,
        {
            "rag_answer": "rag_answer",
            "summarize_material": "summarize_material",
            "generate_quiz": "generate_quiz",
            "generate_flashcards": "generate_flashcards",
        },
    )
    graph.add_edge("rag_answer", END)
    graph.add_edge("summarize_material", END)
    graph.add_edge("generate_quiz", END)
    graph.add_edge("generate_flashcards", END)
    graph.add_edge("external_explanation", END)
    graph.add_edge("destructive_action", END)

    return graph.compile(checkpointer=MemorySaver())


def ask_TsuAssistant(app, question: str, thread_id: str = "student-demo") -> dict[str, Any]:
    """Helper for notebook/demo usage."""

    result = app.invoke(
        {"user_input": question},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result.get("response", result)
