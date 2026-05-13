from pathlib import Path

from TsuAssistant.config import settings


def save_uploaded_files(uploaded_files) -> list[str]:
    saved: list[str] = []
    materials_dir = Path(settings.course_materials_dir)
    materials_dir.mkdir(parents=True, exist_ok=True)

    for uploaded in uploaded_files:
        target = materials_dir / uploaded.name
        if target.exists():
            saved.append(f"Skipped existing file: {target.name}")
            continue
        target.write_bytes(uploaded.getbuffer())
        saved.append(f"Saved: {target.name}")

    return saved
