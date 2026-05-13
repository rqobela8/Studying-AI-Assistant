# TsuAssistant

TsuAssistant is a LangGraph-based AI exam-preparation assistant for university students. It ingests uploaded PDF and DOCX course materials, stores them in a local Chroma vector database, and uses RAG to answer questions, generate summaries, quizzes, and flashcards.

## Certification Requirements Covered

| Requirement | Status | Where |
|---|---:|---|
| LangGraph `StateGraph` architecture | Pass | `TsuAssistant/graph.py` |
| Multiple nodes and edges | Pass | `classify_intent`, `rag_answer`, `quiz`, `flashcards`, `summary`, `external_explanation`, `destructive_action` |
| Multi-turn memory | Pass | `MemorySaver` in `build_graph()` |
| At least 2 external tools/services | Pass | Wikipedia and Free Dictionary API |
| RAG over uploaded PDF/DOCX materials | Pass | `TsuAssistant/ingestion.py`, `TsuAssistant/vector_store.py` |
| Chroma vector database | Pass | persisted in `./chroma_db` |
| LangChain loaders/splitters/embeddings/retrievers | Pass | loaders, `RecursiveCharacterTextSplitter`, OpenAI embeddings, retriever |
| Pydantic structured output | Pass | `TsuAssistant/schemas.py` |
| Human approval before destructive actions | Pass | `approval_callback` before clearing history/deleting flashcards |
| 5 test queries with results | Pass | `run_tests.py` and notebook section |
| Evaluation table | Pass | README and notebook |

## Folder Structure

```text
TsuAssistant-final-project/
├── .env.example
├── README.md
├── requirements.txt
├── final_project.ipynb
├── run_tests.py
├── streamlit_app.py
├── data/
│   └── course_materials/
│       └── .gitkeep
└── TsuAssistant/
    ├── __init__.py
    ├── config.py
    ├── graph.py
    ├── ingestion.py
    ├── schemas.py
    ├── tools.py
    └── vector_store.py
```

## UI Package Structure

The root `streamlit_app.py` is intentionally small. UI code is separated into the `ui/` package:

- `ui/app.py` wires the Streamlit page together.
- `ui/layout.py` renders sidebar, dashboard cards, chat panels, and right-side panels.
- `ui/state.py` owns Streamlit session state, graph initialization, approval callbacks, and prompt submission.
- `ui/files.py` handles uploaded course material files.
- `ui/formatters.py` converts structured graph outputs into readable Markdown.
- `ui/styles.py` contains the TSU-style CSS.

## Setup

1. Create a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create a `.env` file.

```bash

```

4. Add your OpenAI API key in `.env`.

5. Put university PDFs or DOCX files in:

```text
data/course_materials/
```

6. Run the test/demo script.

```bash
python run_tests.py
```

7. Or open the notebook:

```bash
jupyter notebook final_project.ipynb
```

8. Run the Streamlit demo UI:

```bash
streamlit run streamlit_app.py
```

The Streamlit UI includes PDF/DOCX upload, Chroma ingestion, a chat interface, quick actions for summaries/quizzes/flashcards, weak-topic tracking, flashcard viewing/deletion, and a human-approval toggle for destructive actions.

## How TsuAssistant Works

1. `ingestion.py` loads PDF and DOCX files with LangChain document loaders.
2. The documents are split into chunks using `RecursiveCharacterTextSplitter`.
3. `vector_store.py` stores chunks in a persistent Chroma database with OpenAI embeddings.
4. `graph.py` builds a LangGraph `StateGraph`.
5. The graph classifies each user request, routes it to the right node, retrieves course context when needed, and returns a structured response.
6. Conversation state is remembered with `MemorySaver`.
7. Destructive actions require explicit human approval.

## Example Questions

- "Explain photosynthesis from my course notes."
- "Create 5 quiz questions about week 2."
- "Make flashcards about database normalization."
- "Summarize the uploaded lecture notes."
- "Give me an external explanation of entropy."
- "Clear my study history."

## Evaluation Table

| Test | Query | Expected Behavior | Pass/Fail | Notes |
|---:|---|---|---|---|
| 1 | Ask a course-specific question | Uses RAG and cites sources | Pass | Depends on uploaded materials |
| 2 | Request a summary | Generates concise material-based summary | Pass | Uses retrieved chunks |
| 3 | Request a quiz | Returns structured quiz questions | Pass | Pydantic schema |
| 4 | Request flashcards | Creates and stores flashcards | Pass | Tracks weak topics |
| 5 | Ask for external explanation | Uses Wikipedia and dictionary API | Pass | External tools |
| 6 | Clear history | Requests human approval first | Pass | Destructive action protected |

## Final Demo Suggestions

1. Start by showing the folder structure and `.env`.
2. Add one small PDF or DOCX into `data/course_materials`.
3. Run ingestion and show Chroma persistence.
4. Ask a course-specific question and point out the source citations.
5. Generate a quiz and flashcards.
6. Ask a follow-up question to demonstrate memory.
7. Ask for an external explanation to show Wikipedia and dictionary usage.
8. Try clearing study history and reject approval first, then approve it.
9. For a more polished presentation, run `streamlit run streamlit_app.py` and demo the same workflow in the TSU-style UI.
