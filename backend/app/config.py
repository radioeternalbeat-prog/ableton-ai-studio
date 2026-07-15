"""Application configuration using pydantic-settings."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Global application settings loaded from environment."""

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True

    # AI Provider: "ollama" (local, needs macOS 11+) or "openrouter" (cloud, free tier, works on any OS)
    ai_provider: str = "ollama"

    # Ollama AI (Local, Free, Open Source) - requires macOS 11 Big Sur or newer
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "mistral"

    # OpenRouter AI (Cloud, Free tier, works on ANY operating system including old Macs)
    # Get a free API key at https://openrouter.ai/keys (no credit card required)
    openrouter_api_key: str = ""
    openrouter_model: str = "meta-llama/llama-3.1-8b-instruct:free"

    # Ableton OSC
    ableton_osc_host: str = "127.0.0.1"
    ableton_osc_send_port: int = 11000
    ableton_osc_receive_port: int = 11001

    # Database
    database_url: str = "sqlite+aiosqlite:///./ableton_ai.db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # CORS
    frontend_url: str = "http://localhost:3000"
    cors_origins: List[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
