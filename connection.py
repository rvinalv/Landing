import os
from sqlalchemy import create_engine, URL
from urllib.parse import quote_plus
from dotenv import load_dotenv
from chronos import Chronos2Pipeline

load_dotenv("./connection.env")

server = os.getenv("SERVER")
database = os.getenv("DB")
database_insert = os.getenv("DB_INSERT")
username = os.getenv("USERNAME")
password = os.getenv("PASS")

driver = "ODBC Driver 18 for SQL Server"

def get_engine(db: str | None = None):
    db = db or database

    if not all([server, db, username, password]):
        raise ValueError("Database configuration is incomplete.")

    connection_url = URL.create(
        "mssql+pyodbc",
        username=username,
        password=password,
        host=server,
        database=db,
        query={
            "driver": driver,
            "TrustServerCertificate": "yes",
        },
    )

    return create_engine(connection_url)

def load_model():

    pipeline = Chronos2Pipeline.from_pretrained(
        "amazon/chronos-2",
        device_map="cuda"
    )

    return pipeline

engine_insert = get_engine(db="DMDB")
engine = get_engine()