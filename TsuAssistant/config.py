from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-5.4-mini", alias="OPENAI_MODEL")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small", alias="OPENAI_EMBEDDING_MODEL"
    )
    chroma_dir: str = Field(default="./vectorestore/chroma_db", alias="CHROMA_DIR")
    course_materials_dir: str = Field(
        default="./data/course_materials", alias="COURSE_MATERIALS_DIR"
    )

    @property
    def chroma_path(self) -> Path:
        return Path(self.chroma_dir)

    @property
    def materials_path(self) -> Path:
        return Path(self.course_materials_dir)


settings = Settings()
