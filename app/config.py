from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mongodb_uri: str = "mongodb://mongo:27017"
    mongodb_database: str = "flashsale"
    redis_url: str = "redis://redis:6379/0"
    reservation_ttl_seconds: int = 300
    product_cache_ttl_seconds: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()