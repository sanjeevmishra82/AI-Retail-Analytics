from sqlalchemy import text

from database.db_connection import ai_engine
from ai_sql.sql_validator import validate_sql


def execute_sql(query):

    # Step 1: Validate SQL
    valid, message = validate_sql(query)

    if not valid:
        print("SQL rejected:", message)
        return None

    try:

        # Step 2: Connect using read-only database account
        with ai_engine.begin() as connection:

            # Step 3: Enforce read-only transaction
            connection.execute(
                text("SET TRANSACTION READ ONLY")
            )

            # Step 4: Set query timeout to 5 seconds
            connection.execute(
                text("SET LOCAL statement_timeout = '5000ms'")
            )

            # Step 5: Execute approved SQL
            result = connection.execute(text(query))

            # Step 6: Fetch results
            rows = [
                dict(row)
                for row in result.mappings().all()
            ]

            return rows

    except Exception as e:

        print("SQL execution failed:", e)
        return None


if __name__ == "__main__":

    test_query = """
    SELECT product_name, SUM(profit) AS total_profit
    FROM retail_sales
    GROUP BY product_name
    ORDER BY total_profit DESC
    LIMIT 5;
    """

    results = execute_sql(test_query)

    if results is not None:

        print("\nQuery Results:")

        for row in results:
            print(row)