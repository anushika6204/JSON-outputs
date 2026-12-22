import pytest
from pydantic import ValidationError

from json_outputs.fuzz import make_noisy_inputs, measure_fuzz_corpus
from json_outputs.models import Ticket
from json_outputs.service import repair_common_json_noise


def test_fuzz_corpus_contains_100_noisy_inputs_and_repair_improves_rate() -> None:
    assert len(make_noisy_inputs()) == 100

    results = measure_fuzz_corpus()

    assert results.total == 100
    assert results.parse_success_before < results.parse_success_after
    assert results.parse_success_after == 100


def test_format_cleanup_does_not_repair_invalid_ticket_semantics() -> None:
    noisy_invalid = '```json\n{"title":"Missing severity","severity":9,"tags":[]}\n```'
    repaired = repair_common_json_noise(noisy_invalid)

    with pytest.raises(ValidationError):
        Ticket.model_validate_json(repaired)
