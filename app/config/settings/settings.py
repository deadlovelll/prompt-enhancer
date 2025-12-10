from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = 'vk-hr-tek-ai-assistant'

    ELASTISEARCH_URL: str = ''
    ELASTISEARCH_USERNAME: str = ''
    ELASTISEARCH_PASSWORD: str = ''

    PGVECTOR_DSN: str = ''


settings: Settings = Settings()
