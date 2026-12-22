"""Task 4: reject and trace implicit type coercion."""

import argparse
import json

from json_outputs.fake_client import FakeClient
from json_outputs.service import StructuredTicketExtractor, extractor_from_environment
from json_outputs.tracing import TraceWriter

DEMO_RESPONSES = [
    '{"title":"Payment issue","severity":"5","tags":["billing"]}',
    '{"title":"Payment issue","severity":5,"tags":["billing"]}',
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", default="The payment page is unavailable")
    parser.add_argument("--demo", action="store_true", help="Use an offline fixture")
    parser.add_argument("--trace", default="traces/task_04_live.jsonl")
    args = parser.parse_args()
    if args.demo:
        extractor = StructuredTicketExtractor(
            FakeClient(DEMO_RESPONSES),
            trace=TraceWriter(args.trace),
            client_label="offline_fixture",
        )
    else:
        extractor = extractor_from_environment(args.trace)
    ticket = extractor.extract(args.text, attempts=3)
    print(json.dumps(ticket.model_dump(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
