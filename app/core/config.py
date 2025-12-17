from pydantic_settings import BaseSettings,SettingsConfigDict
from pydantic import PostgresDsn

class Settings(BaseSettings):
    DATABASE_URL:PostgresDsn = 'postgresql://postgres:password@localhost:5432/InventoryManagement'
    DB_POOl_SIZE:int = 10
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        case_sensitive=False,
        extra= 'ignore'
    )
    API_KEY:str= "test1234"
    DEBUG:bool= True
    PORT:int = 8000

settings = Settings()