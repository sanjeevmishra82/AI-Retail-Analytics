
from ai_sql.sql_executor import execute_sql
from ai_sql.llm_connector import generate_response
from ai_sql.prompt_template import create_sql_prompt
from ai_sql.sql_validator import validate_sql

import sqlglot
from sqlglot import exp


def has_aggregate(parsed, function_name, column_name):
    for func in parsed.find_all(exp.AggFunc):
        if (
            func.sql_name().upper() == function_name.upper()
            and isinstance(func.this, exp.Column)
            and func.this.name.lower() == column_name.lower()
        ):
            return True

    return False


def grouped_by(parsed, column_name):
    group = parsed.args.get("group")

    if not group:
        return False

    return any(
        isinstance(col, exp.Column)
        and col.name.lower() == column_name.lower()
        for col in group.find_all(exp.Column)
    )


def ordered_descending(parsed):
    order = parsed.args.get("order")

    if not order:
        return False

    return any(
        item.args.get("desc") is True
        for item in order.find_all(exp.Ordered)
    )


def check_query_intent(question, sql_query):

    question = question.lower()

    try:
        parsed = sqlglot.parse_one(sql_query, read="postgres")

        # Overall revenue and profit
        if "total revenue" in question and "total profit" in question:

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales) for revenue."

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit) for total profit."

            if parsed.args.get("group"):
                return False, "Overall totals should not use GROUP BY."

                # Total quantity sold
        elif (
            "total quantity" in question
            or "quantity of products sold" in question
            or "total products sold" in question
        ):

            if not has_aggregate(parsed, "SUM", "quantity"):
                return False, "Use SUM(quantity)."

            if parsed.args.get("group"):
                return False, "Overall quantity should not use GROUP BY."

                    # Total number of unique orders
        elif (
            "how many orders" in question
            or "number of orders" in question
            or "count of orders" in question
            or "total orders" in question
        ):

            if not any(
                func.sql_name().upper() == "COUNT"
                and isinstance(func.this, exp.Distinct)
                and any(
                    isinstance(col, exp.Column)
                    and col.name.lower() == "order_id"
                    for col in func.this.find_all(exp.Column)
                )
                for func in parsed.find_all(exp.AggFunc)
            ):
                return False, "Use COUNT(DISTINCT order_id)."

            if parsed.args.get("group"):
                return False, "Overall order count should not use GROUP BY."

        # Overall revenue
        elif "total revenue" in question:

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if parsed.args.get("group"):
                return False, "Overall revenue should not use GROUP BY."

                    # Highest total sales by product
        elif (
            "product" in question
            and "highest" in question
            and "sales" in question
        ):

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if not grouped_by(parsed, "product_name"):
                return False, "Group by product_name."

            if not ordered_descending(parsed):
                return False, "Use descending order."

            limit = parsed.args.get("limit")

            if not limit or str(limit.expression.this) != "1":
                return False, "Use LIMIT 1."

        # Top products by total sales
        elif (
            "product" in question
            and ("top" in question or "highest" in question)
            and "sales" in question
        ):

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if not grouped_by(parsed, "product_name"):
                return False, "Group by product_name."

            if not ordered_descending(parsed):
                return False, "Use descending order."

            limit = parsed.args.get("limit")

            if not limit or str(limit.expression.this) != "5":
                return False, "Use LIMIT 5."

        # Highest individual order profit
        elif "highest individual order profit" in question:

            if not any(
                col.name.lower() == "order_id"
                for col in parsed.find_all(exp.Column)
            ):
                return False, "The result must identify the order_id."

            if not any(
                col.name.lower() == "profit"
                for col in parsed.find_all(exp.Column)
            ):
                return False, "The result must include profit."

            if parsed.args.get("group"):
                return False, "Individual order results should not use GROUP BY."

            if not ordered_descending(parsed):
                return False, "Order by profit in descending order."

        # Highest total profit by category
        elif "category" in question and (
            "highest profit" in question
            or "highest total profit" in question
        ):

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "category"):
                return False, "Group by category."

            if not ordered_descending(parsed):
                return False, "Use descending order."

        # Highest total profit by region
        elif "region" in question and (
            "highest profit" in question
            or "highest total profit" in question
        ):

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "region"):
                return False, "Group by region."

            if not ordered_descending(parsed):
                return False, "Use descending order."

        # Highest total profit by product
        elif "product" in question and (
            "highest profit" in question
            or "highest total profit" in question
        ):

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "product_name"):
                return False, "Group by product_name."

            if not ordered_descending(parsed):
                return False, "Use descending order."

        # Total profit by product
        elif "profit by product" in question:

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "product_name"):
                return False, "Group by product_name."

        # Highest total sales by region
        elif (
            "region" in question
            and "highest" in question
            and "sales" in question
        ):

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if not grouped_by(parsed, "region"):
                return False, "Group by region."

            if not ordered_descending(parsed):
                return False, "Use descending order."

            limit = parsed.args.get("limit")

            if not limit or str(limit.expression.this) != "1":
                return False, "Use LIMIT 1."

        # Total sales by region
        elif (
            "sales by region" in question
            or "total sales by region" in question
        ):

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if not grouped_by(parsed, "region"):
                return False, "Group by region."

        # Total profit by region
        elif (
            "profit by region" in question
            or "total profit by region" in question
        ):

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "region"):
                return False, "Group by region."

        # Total profit by category
        elif "profit by category" in question:

            if not has_aggregate(parsed, "SUM", "profit"):
                return False, "Use SUM(profit)."

            if not grouped_by(parsed, "category"):
                return False, "Group by category."

        # Overall average profit
        elif "average profit" in question or "avg profit" in question:

            if not has_aggregate(parsed, "AVG", "profit"):
                return False, "Use AVG(profit)."

            if parsed.args.get("group"):
                return False, "Overall average profit should not use GROUP BY."

        # Average selling price after discounts
        elif (
            "average selling price" in question
            or "average unit price" in question
        ):

            if not has_aggregate(parsed, "SUM", "total_sales"):
                return False, "Use SUM(total_sales)."

            if not has_aggregate(parsed, "SUM", "quantity"):
                return False, "Use SUM(quantity)."

            if parsed.args.get("group"):
                return False, "Overall average selling price should not use GROUP BY."

        return True, "Query matches the basic question intent."

    except Exception as e:
        return False, f"Intent validation error: {e}"




def get_fallback_sql(question):

    question = question.lower()

    # Overall revenue and profit
    if "total revenue" in question and "total profit" in question:
        return """
        SELECT
            SUM(total_sales) AS total_revenue,
            SUM(profit) AS total_profit
        FROM retail_sales
        LIMIT 1;
        """

    # Highest individual order profit
    if "highest individual order profit" in question:
        return """
        SELECT order_id, product_name, profit
        FROM retail_sales
        ORDER BY profit DESC
        LIMIT 1;
        """

        # Total quantity sold
    if (
        "total quantity" in question
        or "quantity of products sold" in question
        or "total products sold" in question
    ):
        return """
        SELECT SUM(quantity) AS total_quantity
        FROM retail_sales
        LIMIT 1;
        """

        # Total number of unique orders
    if (
        "how many orders" in question
        or "number of orders" in question
        or "count of orders" in question
        or "total orders" in question
    ):
        return """
        SELECT COUNT(DISTINCT order_id) AS total_orders
        FROM retail_sales
        LIMIT 1;
        """

    # Overall revenue
    if "total revenue" in question:
        return """
        SELECT SUM(total_sales) AS total_revenue
        FROM retail_sales
        LIMIT 1;
        """

    # Overall average profit
    if "average profit" in question or "avg profit" in question:
        return """
        SELECT AVG(profit) AS average_profit
        FROM retail_sales
        LIMIT 1;
        """

    # Highest total profit by category
    if "category" in question and (
        "highest profit" in question
        or "highest total profit" in question
    ):
        return """
        SELECT category, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY category
        ORDER BY total_profit DESC
        LIMIT 1;
        """

    # Highest total sales by region
    if (
        "region" in question
        and "highest" in question
        and "sales" in question
    ):
        return """
        SELECT region, SUM(total_sales) AS total_sales
        FROM retail_sales
        GROUP BY region
        ORDER BY total_sales DESC
        LIMIT 1;
        """

    # Highest total profit by region
    if "region" in question and (
        "highest profit" in question
        or "highest total profit" in question
    ):
        return """
        SELECT region, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY region
        ORDER BY total_profit DESC
        LIMIT 1;
        """

    # Highest total profit by product
    if "product" in question and (
        "highest profit" in question
        or "highest total profit" in question
    ):
        return """
        SELECT product_name, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_profit DESC
        LIMIT 1;
        """

    # Total profit by product
    if "profit by product" in question:
        return """
        SELECT product_name, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_profit DESC
        LIMIT 100;
        """

    # Total sales by region
    if (
        "sales by region" in question
        or "total sales by region" in question
    ):
        return """
        SELECT region, SUM(total_sales) AS total_sales
        FROM retail_sales
        GROUP BY region
        ORDER BY total_sales DESC
        LIMIT 100;
        """

    # Total profit by region
    if (
        "profit by region" in question
        or "total profit by region" in question
    ):
        return """
        SELECT region, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY region
        ORDER BY total_profit DESC
        LIMIT 100;
        """

    # Total profit by category
    if "profit by category" in question:
        return """
        SELECT category, SUM(profit) AS total_profit
        FROM retail_sales
        GROUP BY category
        ORDER BY total_profit DESC
        LIMIT 100;
        """

    # Average selling price after discounts
    if (
        "average selling price" in question
        or "average unit price" in question
    ):
        return """
        SELECT
            SUM(total_sales) / NULLIF(SUM(quantity), 0)
            AS average_selling_price
        FROM retail_sales
        LIMIT 1;
        """

    # Overall total profit
    if "total profit" in question:
        return """
        SELECT SUM(profit) AS total_profit
        FROM retail_sales
        LIMIT 1;
        """

        # Highest total sales by product
    if (
        "product" in question
        and "highest" in question
        and "sales" in question
    ):
        return """
        SELECT
            product_name,
            SUM(total_sales) AS total_sales
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_sales DESC
        LIMIT 1;
        """

    # Top 5 products by total sales
    if (
        "top" in question
        and "product" in question
        and "sales" in question
    ):
        return """
        SELECT
            product_name,
            SUM(total_sales) AS total_sales
        FROM retail_sales
        GROUP BY product_name
        ORDER BY total_sales DESC
        LIMIT 5;
        """

    return None


def generate_sql(question):

    prompt = create_sql_prompt(question)

    print("\nGenerating SQL using AI...")

    sql_query = generate_response(prompt)

    if sql_query:

        valid, message = validate_sql(sql_query)

        print("\nAI SQL Validation:", valid)
        print("Message:", message)

        if valid:

            intent_valid, intent_message = check_query_intent(
                question, sql_query
            )

            print("\nAI Intent Validation:", intent_valid)
            print("Message:", intent_message)

            if intent_valid:
                return sql_query.strip()

    print("\nAI query failed. Checking fallback SQL...")

    fallback_query = get_fallback_sql(question)

    if not fallback_query:
        print("No fallback template available.")
        return None

    valid, message = validate_sql(fallback_query)

    if not valid:
        print("Fallback SQL rejected:", message)
        return None

    intent_valid, intent_message = check_query_intent(
        question, fallback_query
    )

    print("\nFallback Intent Validation:", intent_valid)
    print("Message:", intent_message)

    if intent_valid:
        return fallback_query.strip()

    return None


if __name__ == "__main__":

    print("AI-Powered Retail Analytics Assistant")

    question = input("\nEnter your question: ")

    print("\nUser Question:", question)

    sql = generate_sql(question)

    if sql:

        print("\nApproved SQL Query:")
        print(sql)

        results = execute_sql(sql)

        if results is not None:

            print("\nQuery Results:")

            if results:
                for row in results:
                    print(row)
            else:
                print("No records found.")

        else:
            print("Query execution failed.")

    else:
        print("\nSQL query rejected or no supported fallback available.")