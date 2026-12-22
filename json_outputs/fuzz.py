"""Deterministic noisy-input corpus and before/after parser measurement."""

import json
import time
from dataclasses import asdict, dataclass

from pydantic import ValidationError

from json_outputs.models import Ticket
from json_outputs.service import repair_common_json_noise


@dataclass(frozen=True)
class FuzzResults:
    total: int
    parse_success_before: int
    parse_rate_before: float
    parse_success_after: int
    parse_rate_after: float
    elapsed_ms: float


def make_noisy_inputs(count: int = 100) -> list[str]:
    if count != 100:
        raise ValueError("The assessment corpus is fixed at 100 inputs")
    inputs: list[str] = []
    for index in range(count):
        payload = json.dumps(
            {
                "title": f"Generated ticket {index:03d}",
                "severity": index % 5 + 1,
                "tags": ["fuzz", f"case-{index:03d}"],
            }
        )
        noise_kind = index % 4
        if noise_kind == 0:
            noisy = f"```json\n{payload}\n```"
        elif noise_kind == 1:
            noisy = f"Extracted ticket: {payload} (end)"
        elif noise_kind == 2:
            noisy = payload[:-1] + ",}"
        else:
            noisy = f"```json\nTicket: {payload[:-1]},}}\n```"
        inputs.append(noisy)
    return inputs


def measure_fuzz_corpus() -> FuzzResults:
    inputs = make_noisy_inputs()
    start = time.perf_counter()
    parse_success_before = 0
    parse_success_after = 0
    for raw in inputs:
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            pass
        else:
            try:
                Ticket.model_validate(parsed)
            except ValidationError:
                pass
            else:
                parse_success_before += 1

        try:
            repaired = repair_common_json_noise(raw)
            parsed_repaired = json.loads(repaired)
            Ticket.model_validate(parsed_repaired)
        except (json.JSONDecodeError, ValidationError):
            continue
        parse_success_after += 1

    elapsed_ms = (time.perf_counter() - start) * 1000
    total = len(inputs)
    return FuzzResults(
        total=total,
        parse_success_before=parse_success_before,
        parse_rate_before=parse_success_before / total,
        parse_success_after=parse_success_after,
        parse_rate_after=parse_success_after / total,
        elapsed_ms=elapsed_ms,
    )


def results_as_dict(results: FuzzResults) -> dict[str, int | float]:
    return asdict(results)
