# import json
# from pathlib import Path
#
# from src.database import (
#     register_tables,
#     get_tables,
#     get_all_schemas
# )
#
# register_tables()
#
# print("\nAvailable tables:")
# print(get_tables())
#
# schemas = get_all_schemas()
#
# Path("metadata").mkdir(exist_ok=True)
#
# with open("metadata/schema.json", "w") as f:
#
#     json.dump(schemas, f, indent=4)
#
# print("\nSchema metadata saved successfully.")
#
# from src.database import register_tables
# from src.llm_engine import generate_sql
#
# register_tables()
#
# while True:
#
#     question = input("\nAsk your data: ").strip()
#
#     if question.lower() in ["exit", "quit"]:
#         break
#
#     if not question:
#         continue
#
#     try:
#
#         result = generate_sql(question)
#
#         print("\nGenerated SQL:")
#         print(result["sql"])
#
#         print("\nExplanation:")
#         print(result["explanation"])
#
#         print("\nPerformance:")
#
#         print(
#             "Generation time:",
#             result["generation_time"],
#             "seconds"
#         )
#
#         print(
#             "Input tokens:",
#             result["input_tokens"]
#         )
#
#         print(
#             "Output tokens:",
#             result["output_tokens"]
#         )
#
#     except Exception as e:
#
#         print(f"Error: {e}")

#
# from src.database import (
#     register_tables,
#     get_tables
# )
#
# from src.llm_engine import generate_sql
# from src.sql_validator import validate_sql
#
#
# register_tables()
#
# allowed_tables = get_tables()["name"].tolist()
#
# print("Available tables:", allowed_tables)
#
# while True:
#
#     question = input("\nAsk your data: ").strip()
#
#     if question.lower() in ["exit", "quit"]:
#         break
#
#     if not question:
#         continue
#
#     try:
#
#         result = generate_sql(question)
#
#         print("\nGenerated SQL:")
#         print(result["sql"])
#
#         print("\nExplanation:")
#         print(result["explanation"])
#
#         validated_sql = validate_sql(
#             result["sql"],
#             allowed_tables
#         )
#
#         print("\nValidation: PASSED")
#
#         print("\nValidated SQL:")
#         print(validated_sql)
#
#         print("\nPerformance:")
#
#         print(
#             "Generation time:",
#             result["generation_time"],
#             "seconds"
#         )
#
#         print(
#             "Input tokens:",
#             result["input_tokens"]
#         )
#
#         print(
#             "Output tokens:",
#             result["output_tokens"]
#         )
#
#     except Exception as e:
#
#         print(f"\nError: {e}")



from src.database import (
    register_tables,
    get_tables
)

from src.analytics_engine import analyze_question

from src.insight_engine import generate_insights


def main():

    register_tables()

    allowed_tables = get_tables()["name"].tolist()

    print("\nAI Powered Data Analytics Assistant")

    print("\nAvailable tables:")
    print(allowed_tables)

    while True:

        question = input(
            "\nAsk your data: "
        ).strip()

        if question.lower() in ["exit", "quit"]:
            break

        if not question:
            continue

        try:

            result = analyze_question(
                question,
                allowed_tables
            )

            print("\n" + "=" * 60)
            print("GENERATED SQL")
            print("=" * 60)

            print(result["sql"])

            print("\n" + "=" * 60)
            print("QUERY RESULTS")
            print("=" * 60)

            print(
                result["data"]
                .head(20)
                .to_string(index=False)
            )

            print("\n" + "=" * 60)
            print("PERFORMANCE")
            print("=" * 60)

            print(
                "Execution time:",
                result["execution_time"],
                "seconds"
            )

            print(
                "Total generation and execution time:",
                result["total_time"],
                "seconds"
            )

            print(
                "Rows returned:",
                result["rows_returned"]
            )

            print(
                "SQL retries:",
                result["retry_count"]
            )

            print(
                "Truncated:",
                result["truncated"]
            )

            print("\n" + "=" * 60)
            print("AI INSIGHTS")
            print("=" * 60)

            try:

                insights = generate_insights(
                    question,
                    result
                )

                print(insights)

            except Exception as e:

                print(
                    "Unable to generate insights:",
                    e
                )

        except Exception as e:

            print(f"\nError: {e}")


if __name__ == "__main__":

    main()