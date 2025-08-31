from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASEURL: str
    ENV: str
    DEV_BASE_URL: str
    TEST_BASE_URL: str
    PROD_BASE_URL: str
    PORT: int
    SECRET_KEY: str
    ALGORITHM: str
    VERIFY_EXP_MINUTES: int
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str
    model_config = SettingsConfigDict(
        env_file=".env",
        extra='ignore'
    )

Config = Settings()