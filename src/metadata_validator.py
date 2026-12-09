import json

from config import SCHEMA_PATH, RULES_PATH


def validate_metadata():

    with open(SCHEMA_PATH) as f:
        schemas = json.load(f)

    with open(RULES_PATH) as f:
        rules = json.load(f)

    schema_lookup = {
        table: {
            column["column_name"]
            for column in columns
        }
        for table, columns in schemas.items()
    }

    errors = []

    def check_column(table, column, context):

        if table not in schema_lookup:

            errors.append(
                f"{context}: Table '{table}' does not exist"
            )

        elif column not in schema_lookup[table]:

            errors.append(
                f"{context}: Column '{column}' "
                f"does not exist in '{table}'"
            )

    # Validate table descriptions
    for table in rules.get("table_descriptions", {}):

        if table not in schema_lookup:

            errors.append(
                f"Unknown table description: {table}"
            )

    # Validate relationships
    for relation in rules.get("relationships", []):

        check_column(
            relation["left_table"],
            relation["left_column"],
            "Relationship left side"
        )

        check_column(
            relation["right_table"],
            relation["right_column"],
            "Relationship right side"
        )

    # Validate semantic mappings
    for name, mapping in rules.get(
        "semantic_mappings", {}
    ).items():

        table = mapping.get("table")
        column = mapping.get("column")

        if table and table not in schema_lookup:

            errors.append(
                f"Semantic mapping '{name}': "
                f"Unknown table '{table}'"
            )

        elif table and column:

            check_column(
                table,
                column,
                f"Semantic mapping '{name}'"
            )

    if errors:

        print("\nMetadata validation FAILED:\n")

        for error in errors:
            print(f"- {error}")

        raise ValueError(
            f"Found {len(errors)} metadata errors"
        )

    print("\nMetadata validation PASSED")

    return True