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
    "IF",
"COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "MEDIAN",
    "STDDEV",
    "STDDEV_POP",
    "STDDEV_SAMP",
    "VARIANCE",

    # Date and time functions
    "DATE",
    "CURRENT_DATE",
    "CURRENT_TIMESTAMP",
    "DATE_TRUNC",
    "DATE_PART",
    "DATE_DIFF",
    "DATE_ADD",
    "DATE_SUB",
    "DATEDIFF",
    "EXTRACT",
    "YEAR",
    "MONTH",
    "DAY",
    "HOUR",
    "MINUTE",
    "SECOND",
    "STRFTIME",
    "STRPTIME",
    "TRY_STRPTIME",
    "TIME_TO_STR",
    "STR_TO_TIME",
    "TIMESTAMP_TRUNC",
    "TIMESTAMP_DIFF",
    "TIMESTAMP_ADD",
    "TIMESTAMP_SUB",
    "TS_OR_DS_TO_DATE",

    # Mathematical functions
    "ROUND",
    "ABS",
    "CEIL",
    "FLOOR",
    "POWER",
    "SQRT",

    # String functions
    "LOWER",
    "UPPER",
    "TRIM",
    "LTRIM",
    "RTRIM",
    "LENGTH",
    "SUBSTRING",
    "CONCAT",
    "REPLACE",

    # Null handling
    "COALESCE",
    "NULLIF",
    "IFNULL",

    # Type conversion
    "CAST",
    "TRY_CAST",

    # Conditional expressions
    "CASE",
    "IF",
    "GREATEST",
    "LEAST",

    # Logical expressions
    "AND",
    "OR",
    "NOT"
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
    # Validate SQL functions

    for function in query.find_all(exp.Func):

        # Logical operators are not external functions
        if isinstance(
                function,
                (exp.And, exp.Or, exp.Not)
        ):
            continue

        if isinstance(function, exp.Anonymous):

            function_name = function.name.upper()

        else:

            function_name = function.sql_name().upper()

        if function_name not in ALLOWED_FUNCTIONS:
            raise ValueError(
                f"Function not allowed: {function_name}"
            )

    return query.sql(dialect="duckdb")