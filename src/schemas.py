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