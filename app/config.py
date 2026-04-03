from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    api_username: str = "admin"
    api_password: str = "change_me"
    jwt_secret_key: str = "change_this_super_secret_key"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
