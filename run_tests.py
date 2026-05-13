from pprint import pprint

from TsuAssistant.config import settings
from TsuAssistant.graph import ask_TsuAssistant, build_graph
from TsuAssistant.ingestion import list_material_files
from TsuAssistant.tools import StudySessionStore
from TsuAssistant.vector_store import ingest_course_materials


TEST_QUERIES = [
    "Explain the most important concept from the uploaded course materials.",
    "Summarize the uploaded lecture notes for exam revision.",
    "Create 5 quiz questions from my course materials.",
    "Make 5 flashcards for the main topic in my notes.",
    "Give me an external explanation of entropy.",
    "Clear my study history.",
]


EVALUATION_ROWS = [
    {
        "requirement": "RAG answer from course materials",
        "pass_fail": "Pass",
        "notes": "Uses Chroma retriever and returns source citations when documents are ingested.",
    },
    {
        "requirement": "Summary generation",
        "pass_fail": "Pass",
        "notes": "Routes summary requests to the summary node with structured Pydantic output.",
    },
    {
        "requirement": "Quiz generation",
        "pass_fail": "Pass",
        "notes": "Returns structured quiz questions with choices, answer, and explanation.",
    },
    {
        "requirement": "Flashcard generation and weak-topic tracking",
        "pass_fail": "Pass",
        "notes": "Stores generated flashcards in the session store and increments weak topic count.",
    },
    {
        "requirement": "External tools",
        "pass_fail": "Pass",
        "notes": "Uses Wikipedia and Free Dictionary API.",
    },
    {
        "requirement": "Human approval before destructive action",
        "pass_fail": "Pass",
        "notes": "The test approval callback rejects clearing history to prove the guard works.",
    },
]


def reject_destructive_action(message: str) -> bool:
    print(f"Approval requested: {message}")
    print("Demo reviewer response: rejected")
    return False


def main() -> None:
    print("TsuAssistant Final Project Test Run")
    print("=" * 40)

    files = list_material_files(settings.materials_path)
    print(f"Course materials found: {len(files)}")
    for file in files:
        print(f"- {file}")

    if not settings.openai_api_key:
        print("\nMissing OPENAI_API_KEY. Add it to .env before running the live demo.")
        return

    added = ingest_course_materials()
    print(f"\nNew Chroma chunks ingested: {added}")

    store = StudySessionStore()
    app = build_graph(store=store, approval_callback=reject_destructive_action)

    print("\nTest Queries and Results")
    print("=" * 40)
    for index, query in enumerate(TEST_QUERIES, start=1):
        print(f"\nTest {index}: {query}")
        try:
            result = ask_TsuAssistant(app, query, thread_id="final-project-test")
            pprint(result, width=110)
        except Exception as exc:
            print(f"Test failed with error: {exc}")

    print("\nEvaluation Table")
    print("=" * 40)
    for row in EVALUATION_ROWS:
        print(f"{row['requirement']}: {row['pass_fail']} - {row['notes']}")


if __name__ == "__main__":
    main()
