"""The Pydantic model is the sole source of truth for ticket data."""

from pydantic import BaseModel, ConfigDict, Field


class Ticket(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    title: str = Field(min_length=1, max_length=160)
    severity: int = Field(ge=1, le=5)
    tags: list[str] = Field(max_length=12)


def ticket_json_schema() -> dict[str, object]:
    """Return the JSON Schema generated from the canonical Pydantic model."""
    return Ticket.model_json_schema()
