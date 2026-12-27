import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

load_dotenv()


def create_db_engine(user_variable, password_variable):

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv(user_variable),
        password=os.getenv(password_variable),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )

    return create_engine(url, pool_pre_ping=True)


# Existing connection for the ETL pipeline
engine = create_db_engine("DB_USER", "DB_PASSWORD")


# Separate read-only connection for AI-to-SQL
ai_engine = create_db_engine("AI_DB_USER", "AI_DB_PASSWORD")


def test_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(text("SELECT version()"))

            print("Main database connected successfully!")
            print(result.fetchone()[0])

    except Exception as e:

        print("Main database connection failed!")
        print(e)


def test_ai_connection():

    try:
        with ai_engine.connect() as connection:

            result = connection.execute(
                text("SELECT COUNT(*) FROM public.retail_sales")
            )

            print("AI read-only database connected successfully!")
            print("Total records:", result.scalar())

    except Exception as e:

        print("AI database connection failed!")
        print(e)


if __name__ == "__main__":

    test_connection()
    test_ai_connection()