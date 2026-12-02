from functools import lru_cache

from pydantic_settings import BaseSettings


class Configs(BaseSettings):
    server: str
    db: str
    db_insert: str
    username: str
    password: str
    driver: str = "ODBC Driver 18 for SQL Server"

@lru_cache
def get_configs():
    return Configs()
