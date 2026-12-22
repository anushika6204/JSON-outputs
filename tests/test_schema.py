import pytest
from pydantic import ValidationError

from json_outputs.models import Ticket, ticket_json_schema


def test_schema_is_derived_from_ticket_and_accepts_valid_data() -> None:
    schema = ticket_json_schema()

    assert schema["properties"]["severity"]["maximum"] == 5
    assert schema["additionalProperties"] is False
    assert Ticket.model_validate(
        {"title": "Login issue", "severity": 2, "tags": ["auth"]}
    ).severity == 2


def test_ticket_rejects_out_of_range_severity() -> None:
    with pytest.raises(ValidationError):
        Ticket.model_validate(
            {"title": "Login issue", "severity": 8, "tags": ["auth"]}
        )
