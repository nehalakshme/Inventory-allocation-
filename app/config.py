from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Aptos Omnichannel Inventory Reservation"
    database_url: str = "sqlite:///./inventory.db"
    reservation_ttl_seconds: int = 300
    payment_decline_rate: float = 0.15
    payment_unknown_rate: float = 0.05
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
