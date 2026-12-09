import sqlglot
from sqlglot import exp


ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ROUND",
    "COALESCE",
    "CAST",
    "TRY_CAST",
    "LOWER",
    "UPPER",
    "TRIM",
    "LENGTH",
    "ABS",
    "DATE_TRUNC",
    "CURRENT_DATE",
    "EXTRACT",
    "NULLIF",
    "CASE",
    "IF"
}


def validate_sql(sql, allowed_tables):

    if not sql or not sql.strip():
        raise ValueError("Empty SQL query")

    try:
        statements = sqlglot.parse(
            sql,
            read="duckdb"
        )

    except sqlglot.errors.ParseError as e:
        raise ValueError(f"Invalid SQL syntax: {e}")

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed"
        )

    query = statements[0]

    if not isinstance(query, exp.Select):
        raise ValueError(
            "Only SELECT queries are allowed"
        )

    # Initially disallow complex query structures
    blocked_nodes = (
        exp.Subquery,
        exp.CTE,
        exp.Union,
        exp.Intersect,
        exp.Except,
        exp.Command,
        exp.Into
    )

    for node in query.walk():

        if isinstance(node, blocked_nodes):
            raise ValueError(
                f"Unsupported SQL operation: "
                f"{type(node).__name__}"
            )

    # Validate table names
    allowed_tables = {
        name.lower() for name in allowed_tables
    }

    tables = list(query.find_all(exp.Table))

    if not tables:
        raise ValueError(
            "Query must reference an allowed table"
        )

    for table in tables:

        if not isinstance(table.this, exp.Identifier):
            raise ValueError(
                "External table functions are not allowed"
            )

        if table.db or table.catalog:
            raise ValueError(
                "Qualified database names are not allowed"
            )

        if table.name.lower() not in allowed_tables:
            raise ValueError(
                f"Table not allowed: {table.name}"
            )

    # Validate functions
    for function in query.find_all(exp.Func):

        if isinstance(function, exp.Anonymous):
            name = function.name.upper()
        else:
            name = function.sql_name().upper()

        if name not in ALLOWED_FUNCTIONS:
            raise ValueError(
                f"Function not allowed: {name}"
            )

    return query.sql(dialect="duckdb")