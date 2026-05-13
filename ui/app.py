import streamlit as st

from ui.layout import render_right_panel, render_sidebar, render_subject_cards, render_topbar
from ui.state import (
    THINKING_MARKUP,
    append_assistant_message,
    append_user_message,
    init_state,
    run_prompt,
)
from ui.styles import inject_styles


def configure_page() -> None:
    st.set_page_config(
        page_title="TsuAssistant | TSU Study Assistant",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_chat_message(role: str, content: str) -> None:
    """Render assistant messages with trusted UI HTML, user messages as plain Markdown."""

    st.markdown(content, unsafe_allow_html=(role == "assistant"))


def main() -> None:
    configure_page()
    inject_styles()
    init_state()
    render_sidebar()
    render_topbar()
    render_subject_cards()

    queued = st.session_state.pop("queued_prompt", None)

    left, right = st.columns([2.2, 1], gap="large")

    with left:
        st.markdown(
            '<div class="panel-title"><span class="gold-dot"></span>AI Study Assistant</div>',
            unsafe_allow_html=True,
        )
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                render_chat_message(message["role"], message["content"])

        if queued:
            append_user_message(queued)
            with st.chat_message("user"):
                render_chat_message("user", queued)
            with st.chat_message("assistant"):
                placeholder = st.empty()
                placeholder.markdown(THINKING_MARKUP, unsafe_allow_html=True)
                answer = run_prompt(queued)
                placeholder.markdown(answer, unsafe_allow_html=True)
            append_assistant_message(answer)
            st.rerun()

        prompt = st.chat_input(
            "Ask about your uploaded materials, or request a quiz/summary/flashcards..."
        )
        if prompt:
            append_user_message(prompt)
            with st.chat_message("user"):
                render_chat_message("user", prompt)
            with st.chat_message("assistant"):
                placeholder = st.empty()
                placeholder.markdown(THINKING_MARKUP, unsafe_allow_html=True)
                answer = run_prompt(prompt)
                placeholder.markdown(answer, unsafe_allow_html=True)
            append_assistant_message(answer)
            st.rerun()

    with right:
        render_right_panel()
