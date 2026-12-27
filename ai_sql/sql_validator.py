import sqlglot
from sqlglot import exp


ALLOWED_TABLES = {"retail_sales"}

ALLOWED_COLUMNS = {
    "order_id",
    "order_date",
    "product_name",
    "category",
    "region",
    "quantity",
    "unit_price",
    "discount",
    "cost_price",
    "total_sales",
    "total_cost",
    "profit",
    "profit_margin"
}

# Approved SQL functions
ALLOWED_FUNCTIONS = (
    exp.Sum,
    exp.Max,
    exp.Min,
    exp.Avg,
    exp.Count,
    exp.Nullif
)

MAX_ROWS = 100


def validate_sql(query):

    try:

        # Remove Markdown formatting
        query = query.replace("```sql", "").replace("```", "").strip()

        # Parse SQL
        statements = sqlglot.parse(query, read="postgres")

        if len(statements) != 1 or statements[0] is None:
            return False, "Only one SQL statement is allowed."

        parsed = statements[0]

        # Allow only SELECT
        if not isinstance(parsed, exp.Select):
            return False, "Only SELECT queries are allowed."

        # Reject row-locking queries
        if parsed.args.get("locks"):
            return False, "Locking queries are not allowed."

        # Reject complex query structures
        forbidden_nodes = (
            exp.Subquery,
            exp.CTE,
            exp.Join,
            exp.Union,
            exp.Intersect,
            exp.Except
        )

        for node_type in forbidden_nodes:

            if parsed.find(node_type):
                return False, "Subqueries, CTEs and joins are not allowed."

        # Reject SELECT *
        if parsed.find(exp.Star):
            return False, "Wildcard SELECT is not allowed."

        # Check tables
        tables = list(parsed.find_all(exp.Table))

        if not tables:
            return False, "A table reference is required."

        for table in tables:

            if (
                table.name.lower() not in ALLOWED_TABLES
                or table.db
                or table.catalog
            ):
                return False, "Unauthorized table."

        # Collect column aliases
        aliases = {
            projection.alias.lower()
            for projection in parsed.expressions
            if isinstance(projection, exp.Alias)
        }

        # Check columns
        for column in parsed.find_all(exp.Column):

            column_name = column.name.lower()

            if column_name == "*":
                return False, "Wildcard columns are not allowed."

            if column_name in aliases:
                continue

            if column_name not in ALLOWED_COLUMNS:
                return False, f"Unauthorized column: {column.name}"

        # Allow only approved SQL functions
        for function in parsed.find_all(exp.Func):

            if not isinstance(function, ALLOWED_FUNCTIONS):
                return False, "Unauthorized SQL function."

        # Reject OFFSET
        if parsed.args.get("offset"):
            return False, "OFFSET is not allowed."

        # Require LIMIT
        limit = parsed.args.get("limit")

        if not limit:
            return False, "A LIMIT clause is required."

        limit_value = limit.expression

        if not isinstance(limit_value, exp.Literal):
            return False, "LIMIT must be a numeric value."

        if limit_value.is_string:
            return False, "LIMIT must be numeric."

        row_limit = int(limit_value.this)

        if row_limit < 1 or row_limit > MAX_ROWS:
            return False, f"LIMIT must be between 1 and {MAX_ROWS}."

        return True, "SQL query is valid."

    except Exception as e:

        return False, f"Invalid SQL: {e}"