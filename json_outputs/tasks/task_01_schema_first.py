"""Task 1: derive JSON Schema from the canonical Pydantic model."""

import json

from pydantic import ValidationError

from json_outputs.models import Ticket, ticket_json_schema


def main() -> int:
    print("Schema source: Ticket (Pydantic)")
    print(json.dumps(ticket_json_schema(), indent=2))
    ticket = Ticket.model_validate(
        {"title": "Login issue", "severity": 2, "tags": ["auth"]}
    )
    print(f"VALID: {ticket.model_dump_json()}")
    try:
        Ticket.model_validate(
            {"title": "", "severity": 8, "tags": [], "unexpected": True}
        )
    except ValidationError as error:
        print(f"REJECTED: {len(error.errors())} schema violations")
    else:
        raise AssertionError("Invalid ticket unexpectedly passed validation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
