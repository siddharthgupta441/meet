from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120

    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-mini"

    JIRA_BASE_URL: str | None = None
    JIRA_EMAIL: str | None = None
    JIRA_API_TOKEN: str | None = None
    JIRA_PROJECT_KEY: str | None = None

    SLACK_BOT_TOKEN: str | None = None
    SLACK_DEFAULT_CHANNEL: str = "#general"

    FOLLOWUP_CRON_HOUR: int = 10
    FOLLOWUP_CRON_MINUTE: int = 0



    class Config:
        env_file = ".env"


settings = Settings()
