import json
import time

from config import (
    QUERY_DIR,
    METRIC_REGISTRY_PATH
)

from src.database import con


# ============================================================
# 1. LOAD METRIC REGISTRY
# ============================================================

def load_metric_registry():

    with open(
        METRIC_REGISTRY_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 2. GET AVAILABLE METRICS
# ============================================================

def get_available_metrics(category=None):

    registry = load_metric_registry()

    if category is None:
        return registry

    return {
        metric_id: config
        for metric_id, config in registry.items()
        if config["category"] == category
    }


# ============================================================
# 3. LOAD METRIC SQL
# ============================================================

def load_metric_query(metric_id):

    registry = load_metric_registry()

    if metric_id not in registry:

        raise ValueError(
            f"Unknown metric: {metric_id}"
        )

    metric_config = registry[metric_id]

    query_path = (
        QUERY_DIR / metric_config["query_file"]
    ).resolve()

    if not query_path.is_relative_to(
        QUERY_DIR.resolve()
    ):
        raise ValueError("Invalid query file path.")

    if not query_path.exists():

        raise FileNotFoundError(
            f"SQL file not found: {query_path}"
        )

    sql = query_path.read_text(
        encoding="utf-8"
    )

    return sql, metric_config


# ============================================================
# 4. EXECUTE METRIC
# ============================================================

def execute_metric(metric_id, parameters=None):

    parameters = parameters or {}

    start_time = time.perf_counter()

    sql, metric_config = load_metric_query(
        metric_id
    )

    required_parameters = metric_config.get(
        "parameters",
        []
    )

    missing_parameters = [
        name
        for name in required_parameters
        if name not in parameters
    ]

    if missing_parameters:

        raise ValueError(
            f"Missing parameters: {missing_parameters}"
        )

    unexpected_parameters = (
        set(parameters) - set(required_parameters)
    )

    if unexpected_parameters:

        raise ValueError(
            f"Unexpected parameters: {unexpected_parameters}"
        )

    parameter_values = [
        parameters[name]
        for name in required_parameters
    ]

    df = con.execute(
        sql,
        parameter_values
    ).df()

    execution_time = round(
        time.perf_counter() - start_time,
        3
    )

    return {
        "metric_id": metric_id,
        "metric_name": metric_config["name"],
        "category": metric_config["category"],
        "data": df,
        "sql": sql,
        "parameters": parameters,
        "execution_time": execution_time,
        "rows_returned": len(df)
    }