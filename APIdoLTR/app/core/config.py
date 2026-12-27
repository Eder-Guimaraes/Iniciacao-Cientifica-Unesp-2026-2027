from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    serial_port: str
    serial_baudrate: int

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()