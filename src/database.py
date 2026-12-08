
import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text


# Load database configuration from the project .env file
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))


def get_database_engine():
    """
    Create a SQLAlchemy connection engine for MySQL.
    """

    required_settings = [
        "DB_HOST",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME"
    ]

    missing = [
        setting for setting in required_settings
        if os.getenv(setting) is None
    ]

    if missing:
        raise ValueError(
            f"Missing database settings in .env: {missing}"
        )

    connection_url = URL.create(
        drivername="mysql+mysqlconnector",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(
        connection_url,
        pool_pre_ping=True
    )

    return engine


def test_database_connection():
    """
    Test the MySQL database connection.
    """

    engine = get_database_engine()

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE()")
        )

        database_name = result.scalar_one()

    print("Database connection successful.")
    print("Connected database:", database_name)


if __name__ == "__main__":
    test_database_connection()
