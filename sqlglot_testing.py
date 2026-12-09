# import sqlglot
# from sqlglot import exp
#
# sql = """
# SELECT district, COUNT(*) AS total
# FROM surveys
# GROUP BY district
# """
#
# parsed = sqlglot.parse_one(sql, read="duckdb")
#
# print("Parsed SQL:")
# print(parsed)
#
# print("\nQuery type:")
# print(type(parsed).__name__)
#
# print("\nTables:")
# for table in parsed.find_all(exp.Table):
#     print(table.name)
#
# print("\nColumns:")
# for column in parsed.find_all(exp.Column):
#     print(column.name)
#
# print("\nAST:")
# print(repr(parsed))


from src.sql_validator import validate_sql

allowed_tables = [
    "surveys",
    "family_details",
    "loan_details"
]

queries = [
    "SELECT COUNT(*) FROM surveys",

    "SELECT * FROM surveys LIMIT 10",

    "SELECT id, COUNT(*) FROM family_details GROUP BY id",

    "DROP TABLE surveys",

    "DELETE FROM surveys",

    "SELECT * FROM unknown_table",

    "SELECT * FROM read_parquet('/tmp/private.parquet')",

    "SELECT * FROM surveys; DROP TABLE surveys",

    "SELECT * FROM read_csv_auto('/tmp/private.csv')"
]

for sql in queries:

    print(f"\nSQL: {sql}")

    try:
        result = validate_sql(
            sql,
            allowed_tables
        )

        print("PASSED:", result)

    except ValueError as e:

        print("REJECTED:", e)