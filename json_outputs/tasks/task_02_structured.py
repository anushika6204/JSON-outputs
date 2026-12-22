"""Task 2: call the model using response_format=json_schema and strict mode."""

import argparse
import json

from json_outputs.service import StructuredTicketExtractor, extractor_from_environment
from json_outputs.tracing import TraceWriter
from json_outputs.fake_client import FakeClient

DEMO_RESPONSE = '{"title":"Login issue","severity":2,"tags":["auth"]}'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="?", default="Customer cannot sign in")
    parser.add_argument("--demo", action="store_true", help="Use an offline fixture")
    parser.add_argument("--trace", default="traces/task_02_live.jsonl")
    args = parser.parse_args()
    if args.demo:
        extractor = StructuredTicketExtractor(
            FakeClient([DEMO_RESPONSE]),
            trace=TraceWriter(args.trace),
            client_label="offline_fixture",
        )
    else:
        extractor = extractor_from_environment(args.trace)
    ticket = extractor.extract(args.text, attempts=1)
    print(json.dumps(ticket.model_dump(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())