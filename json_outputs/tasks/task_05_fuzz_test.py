"""Task 5: run 100 noisy inputs and report repair success rates."""

import json
from pathlib import Path

from json_outputs.fuzz import measure_fuzz_corpus, results_as_dict


def main() -> int:
    results = measure_fuzz_corpus()
    report = results_as_dict(results)
    print(json.dumps(report, indent=2, sort_keys=True))
    evidence_path = Path("artifacts/fuzz_results.json")
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Evidence: {evidence_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
