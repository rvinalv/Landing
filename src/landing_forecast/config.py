from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_FILE = PROJECT_ROOT / ".env"

class Configs(BaseSettings):
    server: str
    db: str
    db_insert: str
    username: str
    password: str
    driver: str = "ODBC Driver 18 for SQL Server"

    model_config = SettingsConfigDict(env_file=ENV_FILE)

@lru_cache
def get_configs():
    return Configs()
