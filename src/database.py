import duckdb
from pathlib import Path

# Update this path to your existing Parquet directory
PARQUET_DIR = Path("/Users/abcom/Downloads/my_work/CP data Duck DB/full_replica_data")


con = duckdb.connect(
    config={
        "autoinstall_known_extensions": "false",
        "autoload_known_extensions": "false",
        "allow_unsigned_extensions": "false"
    }
)

con.execute("SET memory_limit = '4GB'")
con.execute("SET threads = 4")
con.execute("SET temp_directory = './duckdb_temp'")
con.execute("SET preserve_insertion_order = false")

def register_tables():

    for file in PARQUET_DIR.glob("*.parquet"):

        table_name = file.stem
        safe_name = table_name.replace('"', '""')
        safe_path = str(file).replace("'", "''")

        con.execute(f"""
            CREATE OR REPLACE VIEW "{safe_name}" AS
            SELECT *
            FROM read_parquet('{safe_path}')
        """)

        print(f"Registered: {table_name}")


def get_tables():

    return con.execute("SHOW TABLES").df()


def get_schema(table_name):

    safe_name = table_name.replace('"', '""')

    return con.execute(
        f'DESCRIBE "{safe_name}"'
    ).df()


def get_all_schemas():

    tables = get_tables()
    schemas = {}

    for table in tables["name"]:

        schema = get_schema(table)

        schemas[table] = schema[
            ["column_name", "column_type"]
        ].to_dict(orient="records")

    return schemas