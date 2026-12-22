import json

import pytest

from json_outputs.fake_client import FakeClient
from json_outputs.service import RepairFailed, StructuredTicketExtractor
from json_outputs.tracing import TraceWriter


def test_repair_feedback_then_returns_only_validated_ticket(tmp_path) -> None:
    fake = FakeClient(
        [
            '{"title":"Bad ticket","severity":9,"tags":[]}',
            '{"title":"Repaired ticket","severity":3,"tags":["support"]}',
        ]
    )
    trace_path = tmp_path / "repair.jsonl"
    extractor = StructuredTicketExtractor(fake, trace=TraceWriter(trace_path))

    ticket = extractor.extract("The app crashes", attempts=3)

    assert ticket.title == "Repaired ticket"
    assert len(fake.completions.calls) == 2
    assert "failed validation" in fake.completions.calls[1]["messages"][-1]["content"]


def test_exhausted_repair_quarantines_invalid_output(tmp_path) -> None:
    fake = FakeClient(['{"title":"","severity":9,"tags":[]}'] * 3)
    trace_path = tmp_path / "failure.jsonl"
    extractor = StructuredTicketExtractor(fake, trace=TraceWriter(trace_path))

    with pytest.raises(RepairFailed, match="quarantined"):
        extractor.extract("Invalid ticket", attempts=3)

    assert len(fake.completions.calls) == 3
    events = [json.loads(line) for line in trace_path.read_text().splitlines()]
    quarantine = [event for event in events if event["event"] == "quarantined_failure"]
    assert quarantine[0]["returned_to_caller"] is False