import streamlit as st

from TsuAssistant.graph import ask_TsuAssistant, build_graph
from TsuAssistant.tools import StudySessionStore
from ui.formatters import response_to_markdown


THINKING_MARKUP = """
<div class="thinking-card">
  <span class="thinking-title">Thinking</span>
  <span class="thinking-dots"><span></span><span></span><span></span></span>
</div>
"""


def streamlit_approval(message: str) -> bool:
    approved = bool(st.session_state.get("approve_next_destructive", False))
    st.session_state.approval_notice = (
        f"Approval requested: {message} Result: {'approved' if approved else 'rejected'}."
    )
    st.session_state.approve_next_destructive = False
    return approved


def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello, I am TsuAssistant. Upload your course materials, ingest them, "
                    "then ask for explanations, summaries, quizzes, or flashcards."
                ),
            }
        ]
    if "store" not in st.session_state:
        st.session_state.store = StudySessionStore()
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = "streamlit-demo"
    if "approve_next_destructive" not in st.session_state:
        st.session_state.approve_next_destructive = False
    if "approval_notice" not in st.session_state:
        st.session_state.approval_notice = ""
    if "app" not in st.session_state:
        st.session_state.app = build_graph(
            store=st.session_state.store,
            approval_callback=streamlit_approval,
        )


def run_prompt(prompt: str) -> str:
    if not prompt.strip():
        return ""

    try:
        response = ask_TsuAssistant(
            st.session_state.app,
            prompt,
            thread_id=st.session_state.thread_id,
        )
        return response_to_markdown(response)
    except Exception as exc:
        return (
            "I could not complete that request. Check your `.env`, API key, "
            f"uploaded materials, and dependencies.\n\nError: `{exc}`"
        )


def append_user_message(prompt: str) -> None:
    if prompt.strip():
        st.session_state.messages.append({"role": "user", "content": prompt})


def append_assistant_message(content: str) -> None:
    if content.strip():
        st.session_state.messages.append({"role": "assistant", "content": content})


def submit_prompt(prompt: str) -> None:
    append_user_message(prompt)
    append_assistant_message(run_prompt(prompt))
