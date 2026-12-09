from src.database import (
    register_tables,
    get_tables
)

from src.query_executor import execute_query


register_tables()

allowed_tables = get_tables()["name"].tolist()

table = allowed_tables[0]

safe_table = table.replace('"', '""')

sql = f"""
SELECT COUNT(*) AS total_records
FROM "{safe_table}"
"""

result = execute_query(
    sql,
    allowed_tables
)

print("\nQuery Results:")
print(result["data"])

print("\nExecution Time:")
print(result["execution_time"], "seconds")

print("\nRows Returned:")
print(result["rows_returned"])

print("\nTruncated:")
print(result["truncated"])