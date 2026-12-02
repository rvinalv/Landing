from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine

from landing_forecast.config import get_configs

config = get_configs()

def get_engine(db: str) -> Engine:

    connection_url = URL.create(
        "mssql+pyodbc",
        username=config.username,
        password=config.password,
        host=config.server,
        database=db,
        query={
            "driver": config.driver,
            "TrustServerCertificate": "yes",
        },
    )

    return create_engine(connection_url, pool_pre_ping=True)


engine = get_engine(config.db)
engine_insert = get_engine(config.db_insert)
