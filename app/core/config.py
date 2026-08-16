from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://journey:journey@localhost:5432/journey_recovery"
    kafka_bootstrap_servers: str = "localhost:29092"
    llm_provider: str = "mock"
    llm_api_key: str = ""
    llm_model: str = "gemini-2.5-flash"
    log_level: str = "INFO"
    auto_start_worker: bool = False
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
