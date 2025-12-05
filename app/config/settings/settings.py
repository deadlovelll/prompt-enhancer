from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = 'vk-hr-tek-ai-assistant'


settings: Settings = Settings()
