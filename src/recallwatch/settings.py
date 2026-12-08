from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RecallWatch"
    data_dir: str = "data"
    database_path: str = "data/recallwatch.db"
    fda_timeout: float = 10.0
    fda_retries: int = 3
    fda_retry_delay: float = 1.0

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8"
    )