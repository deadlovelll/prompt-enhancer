from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Название проекта
    PROJECT_NAME: str = "vk-hr-tek-ai-assistant"

    # Данные для базы elastic
    ELASTISEARCH_URL: str = "http://localhost:9200"
    ELASTISEARCH_USERNAME: str = "elastic"
    ELASTISEARCH_PASSWORD: str = "changeme"
    ELASTISEARCH_INDEX: str = "document_test"

    # Данные для базы pgvector
    PGVECTOR_DSN: str = "postgresql://postgres:postgres@localhost:5432/app"
    
    # Ссылка на сервис авторизации
    AUTH_URL: str = "http://auth_service:8090"

    MODE: str = "DEV"


settings: Settings = Settings()
