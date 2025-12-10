from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Название проекта
    PROJECT_NAME: str = 'vk-hr-tek-ai-assistant'

    # Данные для базы elastic
    ELASTISEARCH_URL: str = "http://localhost:9200"
    ELASTISEARCH_USERNAME: str = "elastic"
    ELASTISEARCH_PASSWORD: str = "changeme"

    # Данные для базы pgvector
    PGVECTOR_DSN: str = "postgresql://postgres:postgres@172.25.0.10:5432/app"


settings: Settings = Settings()
