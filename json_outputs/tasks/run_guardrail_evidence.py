"""Generate trace evidence for budgets, timeouts, hop limits, and quarantine."""

import json
from pathlib import Path
from types import SimpleNamespace

from openai import APITimeoutError

from json_outputs.fake_client import FakeClient
from json_outputs.service import (
    InputBudgetExceeded,
    RepairFailed,
    StepLimitExceeded,
    StructuredTicketExtractor,
)
from json_outputs.tracing import TraceWriter


def main() -> int:
    trace_path = Path("traces/guardrails.jsonl")
    trace_path.parent.mkdir(parents=True, exist_ok=True)
    trace_path.write_text("", encoding="utf-8")
    trace = TraceWriter(trace_path)

    try:
        StructuredTicketExtractor(
            FakeClient([]), trace=trace, max_input_tokens=2
        ).extract("x" * 20)
    except InputBudgetExceeded:
        print("Budget rejection: confirmed")

    timed = StructuredTicketExtractor(
        FakeClient(
            [
                APITimeoutError(request=SimpleNamespace()),
                '{"title":"Recovered","severity":1,"tags":[]}',
            ]
        ),
        trace=trace,
        sleep=lambda _: None,
        client_label="offline_fixture",
    )
    timed.extract("Slow response", attempts=1)
    print("Timeout and transient retry: confirmed")

    limited = StructuredTicketExtractor(
        FakeClient(["not JSON"]),
        trace=trace,
        max_api_hops=1,
        max_transient_retries=0,
        client_label="offline_fixture",
    )
    try:
        limited.extract("Hop limit example", attempts=2)
    except StepLimitExceeded as error:
        print(f"API hop limit: {error}")

    failing = StructuredTicketExtractor(
        FakeClient(['{"title":"","severity":9,"tags":[]}'] * 3),
        trace=trace,
        client_label="offline_fixture",
    )
    try:
        failing.extract("Quarantine example", attempts=3)
    except RepairFailed:
        print("Quarantined failure: confirmed; returned_to_caller=false")

    counts: dict[str, int] = {}
    for line in trace_path.read_text(encoding="utf-8").splitlines():
        event = json.loads(line)["event"]
        counts[event] = counts.get(event, 0) + 1
    print(json.dumps(counts, sort_keys=True))
    print(f"Trace: {trace_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
