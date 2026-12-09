import time
import duckdb

from src.llm_engine import (
    generate_sql,
    correct_sql
)

from src.query_executor import execute_query

from config import MAX_SQL_RETRIES


def analyze_question(question, allowed_tables):

    start_time = time.perf_counter()

    llm_result = generate_sql(question)

    sql = llm_result["sql"]

    attempts = []

    for attempt in range(MAX_SQL_RETRIES + 1):

        if not sql.strip():
            raise ValueError(
                llm_result["explanation"]
            )

        try:

            result = execute_query(
                sql,
                allowed_tables
            )

            result["attempts"] = attempts

            result["retry_count"] = attempt

            result["explanation"] = (
                llm_result["explanation"]
            )

            result["total_time"] = round(
                time.perf_counter() - start_time,
                3
            )

            return result

        except (
            duckdb.BinderException,
            duckdb.ParserException,
            duckdb.CatalogException
        ) as e:

            attempts.append({
                "attempt": attempt + 1,
                "sql": sql,
                "error": str(e)
            })

            print(
                f"\nAttempt {attempt + 1} failed:"
            )

            print(e)

            if attempt >= MAX_SQL_RETRIES:
                raise

            print("\nCorrecting SQL using LLM...")

            llm_result = correct_sql(
                question=question,
                failed_sql=sql,
                error=str(e)
            )

            sql = llm_result["sql"]
            print("\nRaw LLM-generated SQL:")
            print(sql)