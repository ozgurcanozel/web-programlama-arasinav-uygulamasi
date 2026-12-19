from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    secret_key: str
    database_url: str = "sqlite:///./restoran.db"
    jwt_algoritma: str = "HS256"
    token_sure_dakika: int = 60


ayarlar = Ayarlar()
