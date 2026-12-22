# Create and Validate JSON Outputs

This project completes the five structured-output assessment tasks using one
canonical Pydantic model. It has offline demonstrations for repeatable grading
and live OpenAI commands for real model execution. Offline fixtures exercise the
same request construction, validation, repair, and trace paths without
pretending that an API call happened.

## Setup

Use Python 3.10 or newer. From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The requirements are pinned exactly. The live tasks read `OPENAI_API_KEY` from
the process environment; never put the key in a source file or `.env` committed
to Git.

## Run each task

```powershell
python -m json_outputs.tasks.task_01_schema_first
python -m json_outputs.tasks.task_02_structured --demo --trace traces/task_02_demo.jsonl
python -m json_outputs.tasks.task_03_repair_loop --demo --trace traces/task_03_demo.jsonl
python -m json_outputs.tasks.task_04_type_coercion --demo --trace traces/task_04_demo.jsonl
python -m json_outputs.tasks.task_05_fuzz_test
python -m json_outputs.tasks.run_guardrail_evidence
python -m json_outputs.tasks.build_report
python -m pytest -q
```

For a real model request, set the environment variable in the current
PowerShell session and omit `--demo`:

```powershell
$env:OPENAI_API_KEY = "your-key"
python -m json_outputs.tasks.task_02_structured "Customer cannot sign in"
```

Task 3 and Task 4 accept the same text argument. Live requests use
`gpt-4o-mini`, `response_format.type="json_schema"`, and `strict=true`.

## Project map

- `json_outputs/models.py`: strict Pydantic `Ticket`; generated JSON Schema.
- `json_outputs/service.py`: live OpenAI boundary, limits, retries, repair,
  validation, and quarantine.
- `json_outputs/tracing.py`: sanitized JSONL traces.
- `json_outputs/fuzz.py`: fixed-seed, 100-item noisy corpus and metrics.
- `json_outputs/tasks/`: one runnable entry point per assessment task, plus
  trace-evidence and PDF-report commands.
- `tests/`: offline success, failure, guardrail, and measurement tests.
- `traces/`: committed offline execution traces; no prompt contents or secrets.
- `artifacts/`: machine-readable fuzz measurements.
- `reports/json_outputs_assessment_report.pdf`: detailed generated report.

## Evidence and results

The tests use deterministic fake completions, not network responses. They assert
the exact strict-schema request shape, validated success, failed validation,
repair feedback, failure quarantine, strict rejection of `"5"` for an integer,
timeout/backoff behavior, budget refusal, and the hard API-hop limit. The fuzz
command writes exact before/after counts to `artifacts/fuzz_results.json`.
Committed traces can be regenerated with the commands above. Run the tests and
commands from the repository root so Python can resolve the package.

Latest local test output:

```text
> python -m pytest -q
.............                                                            [100%]
13 passed
```

Latest deterministic fuzz output:

```text
total: 100
parse_success_before: 0 (0%)
parse_success_after: 100 (100%)
```

`traces/guardrails.jsonl` captures a budget rejection, timeout firing, a
transient retry with a 0.25-second backoff, the hard hop-limit message, and an
exhausted invalid output marked `returned_to_caller=false`.

Secret scan (PowerShell):

```powershell
git grep -n -I -E 'sk-[A-Za-z0-9]{20,}' -- json_outputs tests
```

No matches are expected. The README intentionally documents the environment
variable name but does not contain a key value.

## Reflection

I treated the Pydantic model as the contract, rather than maintaining a second
hand-written JSON Schema. This keeps local validation and the provider's
structured-output request aligned: the same title bounds, severity range, tag
limit, strict field types, and extra-field policy apply at both boundaries. The
live request path uses the OpenAI SDK's strict `json_schema` response format,
but I also added deterministic offline clients so each important branch can be
tested without credentials, network variability, or API cost.

The repair loop does not relax validation after a bad answer. It sends compact
field-level validation feedback, retries no more than three validation
attempts, and raises a dedicated exception after writing a quarantine event.
Transient network failures have their own bounded exponential retry policy;
timeouts, total API hops, completion size, and approximate input-token budget
are separately controlled. Traces intentionally omit user prompts and response
bodies; they retain event types, field names, type names, model identifiers,
attempt numbers, and latency-independent request metadata. This gives
operational evidence without copying potentially sensitive ticket text into
logs.

The 100-item fuzz corpus injects presentation-level noise (Markdown fences,
surrounding prose, and trailing commas) into valid ticket JSON. It measures
strict parse-and-schema-validation success before and after the conservative
cleanup function. That result demonstrates recoverable formatting noise, not
the ability to infer missing facts or repair arbitrary semantic errors. In
particular, string-to-integer coercion remains rejected and is logged rather
than silently “fixed”.

The main limitation is that live provider behavior was not needed for the
offline test suite; API availability, model-side refusal behavior, pricing, and
provider-specific schema edge cases still require a configured live run.
Prompt token counts are conservative character-based estimates rather than
tokenizer counts. A production deployment should use the provider tokenizer,
add request identifiers and metrics export, and define retention/redaction
policy for traces. Finally, this local project cannot publish a public GitHub
repository or record/upload a Loom/YouTube demo without account access and user
approval; those submission steps remain manual.
