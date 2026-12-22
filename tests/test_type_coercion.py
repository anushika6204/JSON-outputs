import json

import pytest
from pydantic import ValidationError

from json_outputs.fake_client import FakeClient
from json_outputs.models import Ticket
from json_outputs.service import StructuredTicketExtractor
from json_outputs.tracing import TraceWriter


def test_ticket_rejects_string_severity_instead_of_coercing() -> None:
    with pytest.raises(ValidationError):
        Ticket.model_validate_json(
            '{"title":"Payment issue","severity":"5","tags":["billing"]}'
        )


def test_coercion_rejection_is_traced_and_repaired(tmp_path) -> None:
    fake = FakeClient(
        [
            '{"title":"Payment issue","severity":"5","tags":["billing"]}',
            '{"title":"Payment issue","severity":5,"tags":["billing"]}',
        ]
    )
    trace_path = tmp_path / "coercion.jsonl"
    extractor = StructuredTicketExtractor(fake, trace=TraceWriter(trace_path))

    ticket = extractor.extract("Payment page unavailable")

    assert ticket.severity == 5
    events = [json.loads(line) for line in trace_path.read_text().splitlines()]
    rejected = [item for item in events if item["event"] == "type_coercion_rejected"]
    assert rejected[0]["fields"][0]["input_type"] == "str"
