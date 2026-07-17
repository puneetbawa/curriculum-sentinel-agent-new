from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CURRICULUM SENTINEL"
    app_env: str = "development"
    openai_api_key: str | None = None
    openai_model: str = "gpt-5-mini"
    chroma_path: str = "./data/chroma"
    source_of_truth_label: str = "Programme Booklet"
    max_upload_mb: int = 50
    enable_llm: bool = True

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
