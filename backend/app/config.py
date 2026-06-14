from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = Field(...)
    postgres_url: str = Field(...)
    embedding_model: str = "text-embedding-3-large"
    chat_model: str = "gpt-4.1"
    chroma_persist_dir: str = ".chroma_db"
    chroma_collection_name: str = "source_documents"
    top_k: int = 4
    system_prompt_template: str = (
        "Use the following documents as context when answering the user's question. "
        "If the answer is not available in the documents, say you don't know. "
        "After your answer, on a new line, write 'CITED_SOURCES:' followed by a comma-separated "
        "list of the Source IDs (the numbers shown before each document, e.g. 'CITED_SOURCES: 10036') "
        "that you actually used to answer. If you did not use any of the documents, write "
        "'CITED_SOURCES: none'."
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
