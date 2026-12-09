import time
from threading import Timer

from src.database import con
from src.sql_validator import validate_sql

from config import (
    MAX_RESULT_ROWS,
    QUERY_TIMEOUT_SECONDS
)


def execute_query(sql, allowed_tables):

    # Validate before execution
    validated_sql = validate_sql(
        sql,
        allowed_tables
    ).rstrip(";")

    # Restrict returned records
    limited_sql = f"""
        SELECT *
        FROM (
            {validated_sql}
        ) AS query_result
        LIMIT {MAX_RESULT_ROWS + 1}
    """

    start_time = time.perf_counter()

    # Interrupt long-running queries
    timer = Timer(
        QUERY_TIMEOUT_SECONDS,
        con.interrupt
    )

    timer.daemon = True
    timer.start()

    try:

        df = con.execute(limited_sql).df()

    finally:

        timer.cancel()
        timer.join()

    execution_time = (
        time.perf_counter() - start_time
    )

    truncated = len(df) > MAX_RESULT_ROWS

    if truncated:
        df = df.head(MAX_RESULT_ROWS).copy()

    return {
        "data": df,
        "sql": validated_sql,
        "execution_time": round(execution_time, 3),
        "rows_returned": len(df),
        "columns_returned": len(df.columns),
        "truncated": truncated
    }