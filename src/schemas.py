from pydantic import BaseModel


class SQLResponse(BaseModel):

    sql: str
    explanation: str


from typing import Literal
from pydantic import BaseModel, Field

class ChartResponse(BaseModel):

    chart_type: Literal[
        "bar",
        "line",
        "scatter",
        "kpi",
        "table"
    ]

    x: str | None = None

    y: list[str] = Field(
        default_factory=list
    )

    title: str

    explanation: str

class QuestionResponse(BaseModel):

    standalone_question: str

    context_used: bool

    clarification_needed: bool = False

    clarification: str = ""


# ============================================================
# INTENT EXTRACTION SCHEMAS
# ============================================================

class FilterCondition(BaseModel):

    field: str

    operator: Literal[
        "=",
        "!=",
        ">",
        ">=",
        "<",
        "<=",
        "IN",
        "NOT IN",
        "BETWEEN",
        "LIKE",
        "IS NULL",
        "IS NOT NULL"
    ]

    value: str | int | float | bool | list | None = None


class AggregateCondition(BaseModel):

    metric: str

    operator: Literal[
        "=",
        "!=",
        ">",
        ">=",
        "<",
        "<="
    ]

    value: int | float


class SortCondition(BaseModel):

    field: str

    direction: Literal["ASC", "DESC"] = "ASC"


class AnalyticalIntent(BaseModel):

    query_type: Literal[
        "aggregation",
        "ranking",
        "comparison",
        "trend",
        "detail",
        "target_analysis",
        "distribution",
        "unknown"
    ]

    metrics: list[str] = Field(
        default_factory=list
    )

    dimensions: list[str] = Field(
        default_factory=list
    )

    filters: list[FilterCondition] = Field(
        default_factory=list
    )

    aggregate_filters: list[AggregateCondition] = Field(
        default_factory=list
    )

    time_grain: Literal[
        "day",
        "week",
        "month",
        "quarter",
        "year"
    ] | None = None

    sort_by: list[SortCondition] = Field(
        default_factory=list
    )

    limit: int | None = Field(
        default=None,
        ge=1
    )

    target_value: int | float | None = None

    requested_fields: list[str] = Field(
        default_factory=list
    )

    clarification_needed: bool = False

    clarification: str = ""

    explanation: str = ""

    