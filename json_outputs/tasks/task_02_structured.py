"""Task 2: call the model using response_format=json_schema and strict mode."""

import argparse
import json

from json_outputs.service import extractor_from_environment


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", help="Ticket text to extract")
    parser.add_argument("--trace", default="traces/task_02_live.jsonl")
    args = parser.parse_args()
    ticket = extractor_from_environment(args.trace).extract(args.text, attempts=1)
    print(json.dumps(ticket.model_dump(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
