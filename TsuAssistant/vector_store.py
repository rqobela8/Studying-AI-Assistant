import hashlib
from pathlib import Path

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from TsuAssistant.config import settings
from TsuAssistant.ingestion import load_documents, split_documents


def build_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model=settings.openai_embedding_model)


def _chunk_id(doc: Document) -> str:
    """Stable chunk id to avoid duplicate ingestion."""

    source = doc.metadata.get("source", "")
    page = doc.metadata.get("page", "")
    raw = f"{source}:{page}:{doc.page_content}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _unique_chunks(chunks: list[Document]) -> tuple[list[Document], list[str]]:
    """Remove duplicate chunks before sending IDs to Chroma."""

    unique_docs: list[Document] = []
    unique_ids: list[str] = []
    seen_ids: set[str] = set()

    for doc in chunks:
        chunk_id = _chunk_id(doc)
        if chunk_id in seen_ids:
            continue
        seen_ids.add(chunk_id)
        unique_docs.append(doc)
        unique_ids.append(chunk_id)

    return unique_docs, unique_ids


def get_vector_store() -> Chroma:
    Path(settings.chroma_dir).mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name="TsuAssistant_course_materials",
        persist_directory=settings.chroma_dir,
        embedding_function=build_embeddings(),
    )


def ingest_course_materials() -> int:
    """Load materials, split them, and add only new chunks to Chroma."""

    raw_docs = load_documents(settings.materials_path)
    chunks = split_documents(raw_docs)
    if not chunks:
        return 0

    vector_store = get_vector_store()
    chunks, ids = _unique_chunks(chunks)

    existing = vector_store.get(ids=ids)
    existing_ids = set(existing.get("ids", []))

    new_docs: list[Document] = []
    new_ids: list[str] = []
    for doc, chunk_id in zip(chunks, ids, strict=True):
        if chunk_id not in existing_ids:
            new_docs.append(doc)
            new_ids.append(chunk_id)

    if new_docs:
        vector_store.add_documents(new_docs, ids=new_ids)

    return len(new_docs)


def get_retriever(k: int = 4):
    return get_vector_store().as_retriever(search_kwargs={"k": k})
