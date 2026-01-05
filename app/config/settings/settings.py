from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Название проекта
    PROJECT_NAME: str = "vk-hr-tek-ai-assistant"

    # Данные для базы elastic
    ELASTISEARCH_URL: str = "http://elasticsearch:9200"
    ELASTISEARCH_USERNAME: str = "elastic"
    ELASTISEARCH_PASSWORD: str = "changeme"
    ELASTISEARCH_INDEX: str = "document"

    # Данные для базы pgvector
    PGVECTOR_DSN: str = "postgresql://postgres:postgres@pgvector:5432/app"
    PGVECTOR_POOL_SIZE: int = 1000

    # Ссылка на сервис авторизации
    AUTH_URL: str = "http://vk-spring-app:8080"

    MODE: str = "DEV"


settings: Settings = Settings()
