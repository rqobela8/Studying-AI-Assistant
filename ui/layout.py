import streamlit as st

from TsuAssistant.config import settings
from TsuAssistant.ingestion import list_material_files
from TsuAssistant.vector_store import ingest_course_materials
from ui.files import save_uploaded_files


QUICK_ACTIONS = {
    "Explain": "Explain the main topic from my uploaded course materials.",
    "Summary": "Summarize the uploaded lecture notes for exam revision.",
    "Quiz": "Create 5 quiz questions from my course materials.",
    "Flashcards": "Make 5 flashcards for the main topic in my notes.",
    "External": "Give me an external explanation of entropy.",
}


def render_topbar() -> None:
    material_count = len(list_material_files(settings.materials_path))
    flashcard_count = len(st.session_state.store.flashcards)
    history_count = len(st.session_state.store.history)
    weak_count = len(st.session_state.store.weak_topics)

    st.markdown(
        f"""
        <div class="topbar">
          <div>
            <div class="page-title">TsuAssistant</div>
            <div class="page-subtitle">TSU-style exam preparation assistant powered by LangGraph and RAG</div>
          </div>
          <div class="badge-row">
            <span class="badge-pill gold">LangGraph Demo</span>
            <span class="badge-pill">{material_count} files</span>
            <span class="badge-pill">{flashcard_count} flashcards</span>
          </div>
        </div>
        <div class="stat-grid">
          <div class="stat-card"><div class="stat-num">{material_count}</div><div class="stat-lbl">Materials</div></div>
          <div class="stat-card"><div class="stat-num">{history_count}</div><div class="stat-lbl">Study Events</div></div>
          <div class="stat-card"><div class="stat-num">{flashcard_count}</div><div class="stat-lbl">Flashcards</div></div>
          <div class="stat-card"><div class="stat-num">{weak_count}</div><div class="stat-lbl">Weak Topics</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_subject_cards() -> None:
    weak_topics = st.session_state.store.weak_topics
    cards = list(weak_topics.items())[:3]
    demo_cards = [("Course Materials", 1), ("Quiz Practice", 1), ("Flashcards", 1)]

    existing_topics = {topic for topic, _ in cards}
    for topic, score in demo_cards:
        if len(cards) >= 3:
            break
        if topic not in existing_topics:
            cards.append((topic, score))
            existing_topics.add(topic)

    columns = st.columns(3)
    for column, (topic, score) in zip(columns, cards, strict=True):
        progress = min(95, 35 + score * 15)
        label = "Weak topic" if topic in weak_topics else "Demo focus"
        with column:
            st.markdown(
                f"""
            <div class="subject-card">
              <div class="subj-label">{label}</div>
              <div class="subj-name">{topic}</div>
              <div class="progress-bar"><div class="progress-fill" style="width:{progress}%"></div></div>
              <div class="progress-text">{progress}% review priority</div>
            </div>
                """,
                unsafe_allow_html=True,
            )


def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            """
            <div class="tsu-logo">TSU</div>
            <div class="side-title">Tbilisi State University</div>
            <div class="side-subtitle">Study Assistant</div>
            """,
            unsafe_allow_html=True,
        )

        st.subheader("Course Materials")
        uploaded_files = st.file_uploader(
            "Upload PDF or DOCX files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if uploaded_files and st.button("Save uploads", use_container_width=True):
            for message in save_uploaded_files(uploaded_files):
                st.caption(message)

        if st.button("Ingest into Chroma", use_container_width=True):
            with st.spinner("Reading files, splitting chunks, and updating Chroma..."):
                try:
                    added = ingest_course_materials()
                    st.success(f"Added {added} new chunks.")
                except Exception as exc:
                    st.error(f"Ingestion failed: {exc}")

        files = list_material_files(settings.materials_path)
        st.caption(f"{len(files)} material file(s) in data/course_materials")
        with st.expander("View files"):
            if files:
                for file in files:
                    st.write(file.name)
            else:
                st.write("No PDF/DOCX files yet.")

        st.divider()
        st.subheader("Quick Actions")
        for label, prompt in QUICK_ACTIONS.items():
            if st.button(label, use_container_width=True):
                st.session_state.queued_prompt = prompt

        st.divider()
        st.subheader("Human Approval")
        st.session_state.approve_next_destructive = st.toggle(
            "Approve next destructive action",
            value=st.session_state.approve_next_destructive,
            help="Turn this on, then ask TsuAssistant to clear history or delete a flashcard.",
        )
        if st.button("Ask to clear history", use_container_width=True):
            st.session_state.queued_prompt = "Clear my study history."

        if st.session_state.approval_notice:
            st.info(st.session_state.approval_notice)

        if not settings.openai_api_key:
            st.warning("OPENAI_API_KEY is missing. Add it to `.env` before the live demo.")


def render_right_panel() -> None:
    st.markdown(
        '<div class="panel-card"><div class="panel-title"><span class="gold-dot"></span>Demo Checklist</div>',
        unsafe_allow_html=True,
    )
    st.write("1. Upload PDF/DOCX files")
    st.write("2. Ingest into Chroma")
    st.write("3. Ask a RAG question")
    st.write("4. Generate quiz and flashcards")
    st.write("5. Try a destructive action with approval")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title"><span class="gold-dot"></span>Weak Topics</div>',
        unsafe_allow_html=True,
    )
    if st.session_state.store.weak_topics:
        for topic, count in st.session_state.store.weak_topics.items():
            st.write(f"**{topic}**: {count}")
    else:
        st.caption("Generate quizzes or flashcards to start tracking weak topics.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        '<div class="panel-card"><div class="panel-title"><span class="gold-dot"></span>Flashcards</div>',
        unsafe_allow_html=True,
    )
    if st.session_state.store.flashcards:
        for card in st.session_state.store.flashcards.values():
            with st.expander(f"{card.id} | {card.front}"):
                st.write(card.back)
                if st.button(f"Delete {card.id}", key=f"delete-{card.id}"):
                    st.session_state.queued_prompt = f"Delete flashcard {card.id}"
    else:
        st.caption("No flashcards yet.")
    st.markdown("</div>", unsafe_allow_html=True)
