"""Run a read-only SQL Server connection check: python test_connection.py."""

from sqlalchemy import text

from utils.database import get_database_engine


def main() -> int:
    engine = None
    try:
        engine = get_database_engine()
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1")).scalar_one()
        if result != 1:
            print("Connection test failed: unexpected response from SQL Server.")
            return 1
        print("Connection successful: SQL Server returned SELECT 1 = 1.")
        return 0
    except ValueError as exc:
        print(f"Configuration required: {exc}")
        return 1
    except Exception:
        # Driver exceptions may contain connection details; do not print them.
        print(
            "Connection failed. Check that SQL Server is running, the server and "
            "database exist, and your authentication, ODBC driver, and TLS settings "
            "in .env are correct."
        )
        return 1
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
