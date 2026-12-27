import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

load_dotenv()


def get_config(key, default=None):

    # First check Streamlit Cloud Secrets
    try:
        import streamlit as st
        value = st.secrets.get(key)

        if value:
            return value
    except Exception:
        pass

    # Then check environment variables
    value = os.getenv(key)

    if value:
        return value

    return default


def create_db_engine(user_variable, password_variable):

    required_variables = [
        "DB_HOST",
        "DB_NAME",
        user_variable,
        password_variable
    ]

    missing = [
        key for key in required_variables
        if not get_config(key)
    ]

    if missing:
        raise ValueError(
            f"Missing database configuration: {', '.join(missing)}"
        )

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=get_config(user_variable),
        password=get_config(password_variable),
        host=get_config("DB_HOST"),
        port=int(get_config("DB_PORT", "5432")),
        database=get_config("DB_NAME")
    )

    return create_engine(url, pool_pre_ping=True)


# Main connection for ETL pipeline
engine = create_db_engine("DB_USER", "DB_PASSWORD")


# Read-only connection for AI-to-SQL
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