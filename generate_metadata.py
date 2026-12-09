import json
from pathlib import Path

from src.database import (
    register_tables,
    get_all_schemas
)

BASE_DIR = Path(__file__).resolve().parent

register_tables()

schemas = get_all_schemas()

metadata_dir = BASE_DIR / "metadata"
metadata_dir.mkdir(exist_ok=True)

schema_path = metadata_dir / "schema.json"

with open(schema_path, "w") as f:
    json.dump(schemas, f, indent=4)

print("\nSchema metadata generated successfully.")

for table, columns in schemas.items():
    print(f"{table}: {len(columns)} columns")