"""Task 3: retry schema-invalid output and quarantine exhausted failures."""

import argparse
import json

from json_outputs.fake_client import FakeClient
from json_outputs.service import (
    RepairFailed,
    StructuredTicketExtractor,
    extractor_from_environment,
)
from json_outputs.tracing import TraceWriter

DEMO_RESPONSES = [
    '{"title":"Login issue","severity":"urgent","tags":["auth"]}',
    '{"title":"Login issue","severity":3,"tags":["auth"]}',
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", default="Customer cannot sign in")
    parser.add_argument("--demo", action="store_true", help="Use an offline fixture")
    parser.add_argument("--trace", default="traces/task_03_live.jsonl")
    args = parser.parse_args()
    trace = TraceWriter(args.trace)
    if args.demo:
        extractor = StructuredTicketExtractor(
            FakeClient(DEMO_RESPONSES),
            trace=trace,
            client_label="offline_fixture",
        )
    else:
        extractor = extractor_from_environment(args.trace)
    try:
        ticket = extractor.extract(args.text, attempts=3)
    except RepairFailed as error:
        print(f"QUARANTINED: {error}")
        return 2
    print(json.dumps(ticket.model_dump(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())