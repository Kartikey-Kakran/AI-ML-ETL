from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# LLM configuration
MODEL_NAME = "qwen2.5-coder:3b"
TEMPERATURE = 0
CONTEXT_WINDOW = 8192
MAX_OUTPUT_TOKENS = 1024

# DuckDB configuration
DUCKDB_MEMORY_LIMIT = "4GB"
DUCKDB_THREADS = 4
DUCKDB_TEMP_DIR = BASE_DIR / "duckdb_temp"

# Query execution configuration
MAX_RESULT_ROWS = 1000
QUERY_TIMEOUT_SECONDS = 60

# LLM error correction
MAX_SQL_RETRIES = 2

# AI summary configuration
MAX_SUMMARY_ROWS = 30

# Metadata
SCHEMA_PATH = BASE_DIR / "metadata" / "schema.json"
RULES_PATH = BASE_DIR / "metadata" / "business_rules.json"

# ============================================================
# INTENT EXTRACTION CONFIGURATION
# ============================================================

INTENT_MODEL_NAME = MODEL_NAME

INTENT_TEMPERATURE = 0

INTENT_CONTEXT_WINDOW = 4096

INTENT_MAX_OUTPUT_TOKENS = 1024


# ============================================================
# METRIC ENGINE CONFIGURATION
# ============================================================

QUERY_DIR = BASE_DIR / "queries"

METRIC_REGISTRY_PATH = (
    BASE_DIR / "metadata" / "metric_registry.json"
)

DASHBOARD_REFRESH_SECONDS = 30