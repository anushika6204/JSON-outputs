import json

import pytest

from json_outputs.fake_client import FakeClient
from json_outputs.service import RepairFailed, StructuredTicketExtractor
from json_outputs.tracing import TraceWriter


def test_extractor_sends_strict_schema_and_returns_validated_ticket(
    tmp_path,
) -> None:
    fake = FakeClient(['{"title":"Login issue","severity":2,"tags":["auth"]}'])
    trace_path = tmp_path / "structured.jsonl"
    extractor = StructuredTicketExtractor(
        fake, trace=TraceWriter(trace_path), client_label="offline_fixture"
    )

    result = extractor.extract("Customer cannot sign in", attempts=1)

    assert result.title == "Login issue"
    request = fake.completions.calls[0]
    assert request["response_format"]["type"] == "json_schema"
    assert request["response_format"]["json_schema"]["strict"] is True
    assert request["timeout"] == 12.0
    events = [json.loads(line)["event"] for line in trace_path.read_text().splitlines()]
    assert "model_call_started" in events
    assert "validation_succeeded" in events


def test_extractor_does_not_return_invalid_model_output() -> None:
    fake = FakeClient(['{"title":"","severity":2,"tags":[]}'])
    extractor = StructuredTicketExtractor(fake)

    with pytest.raises(RepairFailed):
        extractor.extract("Malformed ticket", attempts=1)