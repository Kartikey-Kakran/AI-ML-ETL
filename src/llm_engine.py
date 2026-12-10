import json
import time
import ollama

from pathlib import Path
from datetime import date
from src.schemas import SQLResponse

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_NAME = "qwen2.5-coder:3b"

SCHEMA_PATH = BASE_DIR / "metadata" / "schema.json"

RULES_PATH = BASE_DIR / "metadata" / "business_rules.json"


def load_metadata():

    with open(SCHEMA_PATH) as f:
        schemas = json.load(f)

    with open(RULES_PATH) as f:
        business_rules = json.load(f)

    return schemas, business_rules


def generate_sql(question):

    schemas, business_rules = load_metadata()

    allowed_tables = list(schemas.keys())

    system_prompt = f"""
You are an expert DuckDB SQL developer.

Your task is to convert natural language questions
into accurate DuckDB SQL queries.

Current date: {date.today()}

DATABASE SCHEMA:
{json.dumps(schemas, separators=(',', ':'))}

BUSINESS RULES:
{json.dumps(business_rules, separators=(',', ':'))}

AVAILABLE PHYSICAL TABLES:
{json.dumps(allowed_tables)}

QUERY INTENT AND AGGREGATION RULES:

Before generating SQL, identify:

1. Requested metrics.
2. Requested grouping dimensions.
3. Requested filters.
4. Required tables.
5. Required ordering.
6. Required result limit.

STRICT REQUIREMENTS:

- Include every explicitly requested grouping dimension.
- Do not introduce additional grouping dimensions.
- Use only tables necessary to answer the question.
- Do not introduce filters that the user did not request.
- Date-wise, daily and day-wise analysis must include
  a calendar date in SELECT and GROUP BY.
- Monthly analysis must group by month.
- District-wise analysis must group by district.
- Assembly-wise analysis must group by assembly.
- Booth-wise analysis must group by booth.
- Do not join geographical tables unless geography
  is required by the question.
- SQL examples are reference patterns, not fixed queries.
- Never copy unrelated dimensions or filters from examples.
- Verify that the final SQL answers the actual question
  before returning it.

STRICT TABLE RULES:
- Use only the exact physical table names listed above.
- Never shorten or rename physical table names.
- Never use generic table names such as surveys,
  family_details, loan_details or migrated_details.
- SQL aliases are permitted, but the underlying
  physical table names must match the schema.
- Always double-quote physical table names.
- If a required table or column does not exist,
  return an empty SQL string and explain why.
  
GEOGRAPHICAL ANALYSIS RULES:

- Follow the relationships defined in business rules.
- District, assembly and booth attributes are
  available in the geographical mapping table.
- Use the specified joining keys.
- Follow semantic_mappings to identify the correct
  physical columns.
- Use sql_examples as reference examples.
- Do not copy an example blindly if the user's
  question is different.
- Only join tables required to answer the question.
- Always qualify columns with table aliases
  when joining multiple tables.
  
PHYSICAL COLUMN RULES:

- Physical column names may contain spelling mistakes.
- Never correct the spelling of a physical column name.
- Use the exact column names supplied in the schema.
- Use semantic_mappings to translate business terms
  into physical column names.
- You may use readable aliases for output columns.
- Verify every column against the corresponding
  table schema before returning SQL.

INSTRUCTIONS:

1. Generate only read-only SELECT queries.
2. Use only available tables and columns.
3. Follow the provided joining relationships.
4. Avoid duplicate counting after joins.
5. Use DuckDB-compatible SQL syntax.
6. Do not invent columns or tables.
7. Do not use external files or table functions.
8. If the question cannot be answered, return
   an empty SQL string and explain why.

Return JSON with the following fields:

{{
    "sql": "Generated SQL query",
    "explanation": "Brief explanation of the query"
}}
"""

    start_time = time.perf_counter()

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
        # format="json",
        format=SQLResponse.model_json_schema(),
        options={
            "temperature": 0,
            "num_ctx": 8192,
            "num_predict": 1024
        }
    )

    print("\n========== LLM DEBUG ==========")

    print("Original question:", question)

    print("Prompt characters:", len(system_prompt))

    print(
        "Input tokens:",
        response.get("prompt_eval_count", 0)
    )

    print(
        "Output tokens:",
        response.get("eval_count", 0)
    )

    print(
        "Total tokens:",
        response.get("prompt_eval_count", 0)
        + response.get("eval_count", 0)
    )

    print("===============================")

    elapsed_time = time.perf_counter() - start_time

    # result = json.loads(
    #     response["message"]["content"]
    # )
    validated_response = SQLResponse.model_validate_json(
        response["message"]["content"]
    )

    result = validated_response.model_dump()

    result["generation_time"] = round(elapsed_time, 2)

    result["input_tokens"] = response.get(
        "prompt_eval_count", 0
    )

    result["output_tokens"] = response.get(
        "eval_count", 0
    )

    return result

##### sql correction #####
def correct_sql(question, failed_sql, error):

    schemas, business_rules = load_metadata()
    allowed_tables = list(schemas.keys())

    prompt = f"""
You are an expert DuckDB SQL developer.

Correct the failed SQL query.

DATABASE SCHEMA:
{json.dumps(schemas, separators=(',', ':'))}

BUSINESS RULES:
{json.dumps(business_rules, separators=(',', ':'))}

ORIGINAL QUESTION:
{question}

FAILED SQL:
{failed_sql}

DATABASE ERROR:
{error}

AVAILABLE PHYSICAL TABLES:
{json.dumps(allowed_tables)}

QUERY INTENT AND AGGREGATION RULES:

Before generating SQL, identify:

1. Requested metrics.
2. Requested grouping dimensions.
3. Requested filters.
4. Required tables.
5. Required ordering.
6. Required result limit.

STRICT REQUIREMENTS:

- Include every explicitly requested grouping dimension.
- Do not introduce additional grouping dimensions.
- Use only tables necessary to answer the question.
- Do not introduce filters that the user did not request.
- Date-wise, daily and day-wise analysis must include
  a calendar date in SELECT and GROUP BY.
- Monthly analysis must group by month.
- District-wise analysis must group by district.
- Assembly-wise analysis must group by assembly.
- Booth-wise analysis must group by booth.
- Do not join geographical tables unless geography
  is required by the question.
- SQL examples are reference patterns, not fixed queries.
- Never copy unrelated dimensions or filters from examples.
- Verify that the final SQL answers the actual question
  before returning it.

STRICT TABLE RULES:
- Use only the exact physical table names listed above.
- Never shorten or rename physical table names.
- Never use generic table names such as surveys,
  family_details, loan_details or migrated_details.
- SQL aliases are permitted, but the underlying
  physical table names must match the schema.
- Always double-quote physical table names.
- If a required table or column does not exist,
  return an empty SQL string and explain why.
  
GEOGRAPHICAL ANALYSIS RULES:

- Follow the relationships defined in business rules.
- District, assembly and booth attributes are
  available in the geographical mapping table.
- Use the specified joining keys.
- Follow semantic_mappings to identify the correct
  physical columns.
- Use sql_examples as reference examples.
- Do not copy an example blindly if the user's
  question is different.
- Only join tables required to answer the question.
- Always qualify columns with table aliases
  when joining multiple tables.

PHYSICAL COLUMN RULES:

- Physical column names may contain spelling mistakes.
- Never correct the spelling of a physical column name.
- Use the exact column names supplied in the schema.
- Use semantic_mappings to translate business terms
  into physical column names.
- You may use readable aliases for output columns.
- Verify every column against the corresponding
  table schema before returning SQL.

INSTRUCTIONS:
- Correct the SQL using the supplied schema.
- Preserve the original question's meaning.
- Use only available tables and columns.
- Generate only a SELECT query.
- Do not use external files or table functions.
- Do not use CTEs or subqueries.
- Return an empty SQL string if correction is impossible.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": prompt
            }
        ],
        format=SQLResponse.model_json_schema(),
        options={
            "temperature": 0,
            "num_ctx": 8192,
            "num_predict": 1024
        }
    )

    result = SQLResponse.model_validate_json(
        response["message"]["content"]
    )

    return result.model_dump()