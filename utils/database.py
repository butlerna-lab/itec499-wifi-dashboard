import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import URL


def get_database_engine() -> Engine:
    """Create a SQLAlchemy engine using the project's local environment settings."""
    load_dotenv(dotenv_path=Path(__file__).resolve().parents[1] / ".env")
    server = os.getenv("MSSQL_SERVER")
    database = os.getenv("MSSQL_DATABASE")
    if not server or not database:
        raise ValueError("Set MSSQL_SERVER and MSSQL_DATABASE in the .env file.")

    trusted_connection = (
        os.getenv("MSSQL_TRUSTED_CONNECTION", "yes").strip().lower()
        in {"yes", "true", "1"}
    )
    query = {
        "driver": os.getenv("MSSQL_DRIVER", "ODBC Driver 18 for SQL Server"),
        "TrustServerCertificate": os.getenv(
            "MSSQL_TRUST_SERVER_CERTIFICATE", "no"
        ),
    }
    if trusted_connection:
        query["Trusted_Connection"] = "yes"
        username = None
        password = None
    else:
        username = os.getenv("MSSQL_USERNAME")
        password = os.getenv("MSSQL_PASSWORD")
        if not username or not password:
            raise ValueError(
                "Set MSSQL_USERNAME and MSSQL_PASSWORD when trusted "
                "connection is disabled."
            )

    connection_url = URL.create(
        "mssql+pyodbc",
        username=username,
        password=password,
        host=server,
        database=database,
        query=query,
    )
    return create_engine(connection_url, connect_args={"timeout": 5})
