import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    ai_provider: str = os.getenv("AI_PROVIDER", "ollama")

    ollama_base_url: str = os.getenv(
        "OLLAMA_BASE_URL", "http://localhost:11434"
    )
    ollama_chat_model: str = os.getenv(
        "OLLAMA_CHAT_MODEL", "qwen2.5:7b"
    )
    ollama_embedding_model: str = os.getenv(
        "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"
    )

    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    chat_model: str = os.getenv(
        "OPENAI_CHAT_MODEL", "gpt-4o-mini"
    )
    embedding_model: str = os.getenv(
        "OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"
    )


settings = Settings()