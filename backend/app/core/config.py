from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    bybit_api_key: str = Field(default="", alias="BYBIT_API_KEY")
    bybit_api_secret: str = Field(default="", alias="BYBIT_API_SECRET")
    bybit_testnet: bool = Field(default=True, alias="BYBIT_TESTNET")
    bybit_category: str = Field(default="linear", alias="BYBIT_CATEGORY")
    bybit_symbol: str = Field(default="NEARUSDT", alias="BYBIT_SYMBOL")
    database_url: str = Field(default="", alias="DATABASE_URL")
    cors_origins: str = Field(default="http://localhost:5173,https://*.vercel.app", alias="CORS_ORIGINS")
    frontend_url: str = Field(default="", alias="FRONTEND_URL")

    @property
    def bybit_base_url(self) -> str:
        if self.bybit_testnet:
            return "https://api-testnet.bybit.com"
        return "https://api.bybit.com"

    @property
    def bybit_ws_url(self) -> str:
        if self.bybit_testnet:
            return "wss://stream-testnet.bybit.com/v5/public"
        return "wss://stream.bybit.com/v5/public"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    class Config:
        env_file = ".env"
        populate_by_name = True


settings = Settings()
