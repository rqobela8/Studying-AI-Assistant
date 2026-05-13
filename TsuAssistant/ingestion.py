from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def list_material_files(materials_dir: str | Path) -> list[Path]:
    """Return supported course material files."""

    root = Path(materials_dir)
    root.mkdir(parents=True, exist_ok=True)
    return sorted(
        path for path in root.rglob("*") if path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def load_documents(materials_dir: str | Path) -> list[Document]:
    """Load PDF and DOCX course materials with LangChain loaders."""

    documents: list[Document] = []

    for path in list_material_files(materials_dir):
        if path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(path))
        elif path.suffix.lower() == ".docx":
            loader = Docx2txtLoader(str(path))
        else:
            continue

        loaded = loader.load()
        for doc in loaded:
            doc.metadata["source"] = str(path)
            doc.metadata["file_name"] = path.name
        documents.extend(loaded)

    return documents


def split_documents(
    documents: list[Document], chunk_size: int = 900, chunk_overlap: int = 150
) -> list[Document]:
    """Split course documents into retrievable chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_documents(documents)
