# Architecture

## Data flow

```text
Ticket text
    |
    v
Input budget check ---- reject + trace if over budget
    |
    v
OpenAI chat completion
  response_format = json_schema
  strict = true
  per-request timeout
    |
    v
Ticket.model_validate_json()
    | valid                         | invalid
    v                               v
Return validated Ticket      Trace validation/type error
                              Feedback appended to messages
                              Retry (maximum 3 validations)
                                      |
                       attempts exhausted: quarantine + exception
```

Transient API failures are retried independently with capped exponential
backoff. All model calls share a hard six-hop cap per extraction. The extractor
never returns raw response text or an unvalidated model instance.

## Modules

| Path | Responsibility |
| --- | --- |
| `json_outputs/models.py` | Canonical strict Pydantic model and generated JSON Schema. |
| `json_outputs/service.py` | Strict OpenAI request, budgets, timeouts, retries, schema validation, repair, and quarantine. |
| `json_outputs/tracing.py` | Thread-safe, append-only structured JSONL event writer. |
| `json_outputs/fake_client.py` | Deterministic completion fixtures for demos and tests. |
| `json_outputs/fuzz.py` | Deterministic 100-input formatting-noise corpus and before/after metrics. |
| `json_outputs/tasks/` | CLI entry points corresponding to assessment tasks. |
| `tests/` | Offline tests for success, failure, limits, retry, and coercion rejection. |

## Trust and data boundaries

- `OPENAI_API_KEY` is read only from the process environment.
- Traces never include prompt text, response bodies, or credentials.
- Invalid responses are represented in traces by field paths, validation
  categories, and Python input type names; exhausted responses are quarantined.
- The example's input token count is an estimate (`ceil(characters / 4)`), not
  an exact provider tokenizer count.
- Offline fixture traces explicitly label their provider as `offline_fixture`.

## Operational limits

| Control | Limit |
| --- | ---: |
| Validation/repair attempts | 3 |
| API hops per extraction, including transient retries | 6 |
| Transient retries per model call | 2 |
| Per-request timeout | 12 seconds |
| Estimated input tokens | 4096 |
| Completion tokens | 512 |
| Retry backoff | 0.25s, 0.5s, capped at 2s |

## Verification

`python -m pytest -q` exercises the service with local fake completions. Task
entry points `task_02_structured`, `task_03_repair_loop`, and
`task_04_type_coercion` support `--demo` for repeatable no-network execution.
`task_05_fuzz_test` produces a JSON artifact with success counts and rates.
`run_guardrail_evidence` emits a trace containing budget refusal, timeout,
transient retry, step-limit, and quarantine events. `build_report` generates a
standalone PDF from the code and measured results.
