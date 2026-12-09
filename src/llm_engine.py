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

    system_prompt = f"""
You are an expert DuckDB SQL developer.

Your task is to convert natural language questions
into accurate DuckDB SQL queries.

Current date: {date.today()}

DATABASE SCHEMA:
{json.dumps(schemas, separators=(',', ':'))}

BUSINESS RULES:
{json.dumps(business_rules, separators=(',', ':'))}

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