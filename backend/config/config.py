import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # APInex configuration
    APINEX_BASE_URL: str = "https://api.openai.com/v1"
    APINEX_API_KEY: str = os.getenv("APINEX_API_KEY", "")
    APINEX_MODEL: str = os.getenv("APINEX_MODEL", "gpt-4o")

    # SerpApi configuration
    SERPAPI_API_KEY: str = os.getenv("SERPAPI_API_KEY", "")

    # Default research configuration & limits
    MAX_RESEARCH_ITERATIONS: int = 3
    MAX_SEARCH_QUERIES_PER_ITERATION: int = 3
    MAX_SOURCES_PER_QUERY: int = 10
    MAX_EVIDENCE_PER_SECTION: int = 12
    MAX_CONCURRENT_LLM_CALLS: int = 4
    TIMEOUT_SECONDS: int = 120

    class Config:
        env_file = ".env"

settings = Settings()
