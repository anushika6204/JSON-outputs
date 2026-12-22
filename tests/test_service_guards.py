import json
from types import SimpleNamespace

import pytest
from openai import APITimeoutError

from json_outputs.fake_client import FakeClient
from json_outputs.service import (
    InputBudgetExceeded,
    StepLimitExceeded,
    StructuredTicketExtractor,
)
from json_outputs.tracing import TraceWriter


def test_budget_refuses_large_input_before_model_call(tmp_path) -> None:
    fake = FakeClient([])
    trace_path = tmp_path / "budget.jsonl"
    extractor = StructuredTicketExtractor(
        fake, trace=TraceWriter(trace_path), max_input_tokens=2
    )

    with pytest.raises(InputBudgetExceeded):
        extractor.extract("x" * 20)

    assert not fake.completions.calls
    assert json.loads(trace_path.read_text().splitlines()[0])["event"] == "budget_rejected"


def test_timeout_is_logged_and_transient_retry_uses_backoff(tmp_path) -> None:
    fake = FakeClient(
        [
            APITimeoutError(request=SimpleNamespace()),
            APITimeoutError(request=SimpleNamespace()),
            '{"title":"Recovered","severity":1,"tags":[]}',
        ]
    )
    trace_path = tmp_path / "timeout.jsonl"
    delays: list[float] = []
    extractor = StructuredTicketExtractor(
        fake,
        trace=TraceWriter(trace_path),
        sleep=delays.append,
    )

    ticket = extractor.extract("Slow response", attempts=1)

    assert ticket.title == "Recovered"
    assert delays == [0.25, 0.5]
    events = [json.loads(line)["event"] for line in trace_path.read_text().splitlines()]
    assert "timeout_fired" in events
    assert "transient_retry" in events


def test_api_hop_limit_is_hard_capped_and_traced(tmp_path) -> None:
    fake = FakeClient(["not json"] * 4)
    trace_path = tmp_path / "step_limit.jsonl"
    extractor = StructuredTicketExtractor(
        fake,
        trace=TraceWriter(trace_path),
        max_api_hops=1,
        max_transient_retries=0,
    )

    with pytest.raises(StepLimitExceeded, match="API hop limit"):
        extractor.extract("A ticket", attempts=2)

    assert len(fake.completions.calls) == 1
    events = [json.loads(line)["event"] for line in trace_path.read_text().splitlines()]
    assert events[-1] == "step_limit_reached"
