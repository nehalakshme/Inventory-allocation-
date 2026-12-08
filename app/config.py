from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "aptos-inventory-allocation"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://inventory_user:change_me@localhost:5432/inventory_db"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
