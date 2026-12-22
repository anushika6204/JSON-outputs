"""Build a detailed PDF report for the JSON outputs assessment."""

import json
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
)

from json_outputs.fuzz import measure_fuzz_corpus, results_as_dict

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "reports" / "json_outputs_assessment_report.pdf"


def read_fuzz_results() -> dict[str, int | float]:
    path = ROOT / "artifacts" / "fuzz_results.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return results_as_dict(measure_fuzz_corpus())


def build_report() -> Path:
    fuzz = read_fuzz_results()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#15324b"),
            fontSize=23,
            leading=29,
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            textColor=colors.HexColor("#176b87"),
            spaceBefore=10,
        )
    )
    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Create and Validate JSON Outputs — Assessment Report",
        author="Assessment project",
    )
    story = [
        Spacer(1, 24 * mm),
        Paragraph("Create and Validate JSON Outputs", styles["ReportTitle"]),
        Paragraph(
            "Structured output, schema validation, repair, coercion controls, "
            "and fuzz measurements",
            styles["Heading2"],
        ),
        Spacer(1, 8 * mm),
        Paragraph(
            "Generated "
            + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            styles["Normal"],
        ),
        Spacer(1, 18 * mm),
        Paragraph("Executive summary", styles["SectionHeading"]),
        Paragraph(
            "This project implements five runnable tasks around a single strict "
            "Pydantic schema. Model requests use OpenAI's JSON Schema structured "
            "output mode. Every response is validated before return; failed "
            "responses receive bounded field-level repair feedback, and exhausted "
            "failures are quarantined. Offline fixtures provide reproducible "
            "evidence without requiring credentials or network access.",
            styles["BodyText"],
        ),
        Paragraph("Assessment coverage", styles["SectionHeading"]),
        Table(
            [
                ["Task", "Implementation", "Evidence"],
                ["1 — Schema first", "Ticket model is the schema source.", "Schema and validation tests"],
                ["2 — Structured output", "strict=true JSON Schema request.", "Request-shape test and JSONL trace"],
                ["3 — Repair loop", "At most 3 validation attempts.", "Repair and quarantine tests"],
                ["4 — Type coercion", "Strict fields reject string severity.", "Coercion test and trace"],
                ["5 — Fuzz", "100 noisy JSON inputs measured.", "Fuzz JSON results and tests"],
            ],
            colWidths=[35 * mm, 77 * mm, 52 * mm],
            repeatRows=1,
        ),
        Paragraph("Measured fuzz results", styles["SectionHeading"]),
        Table(
            [
                ["Measurement", "Result"],
                ["Corpus size", str(fuzz["total"])],
                [
                    "Valid before cleanup",
                    f'{fuzz["parse_success_before"]}/{fuzz["total"]} '
                    f'({fuzz["parse_rate_before"]:.0%})',
                ],
                [
                    "Valid after cleanup",
                    f'{fuzz["parse_success_after"]}/{fuzz["total"]} '
                    f'({fuzz["parse_rate_after"]:.0%})',
                ],
                ["Local processing time", f'{fuzz["elapsed_ms"]:.2f} ms'],
            ],
            colWidths=[75 * mm, 89 * mm],
        ),
        PageBreak(),
        Paragraph("Design and control flow", styles["SectionHeading"]),
        Paragraph(
            "The extraction pipeline checks an approximate input-token budget, "
            "calls the model with a strict schema response format and per-call "
            "timeout, and parses the response with Ticket.model_validate_json. "
            "Validation failure yields structured field feedback in the next "
            "user message. The public method returns a Ticket only after "
            "successful validation; otherwise it raises RepairFailed after "
            "recording quarantine metadata.",
            styles["BodyText"],
        ),
        Paragraph("Runtime guardrails", styles["SectionHeading"]),
        Table(
            [
                ["Control", "Configured behavior"],
                ["Validation attempts", "Maximum 3"],
                ["API hops", "Maximum 6 per extraction"],
                ["Transient retry", "Maximum 2 retries per call"],
                ["Backoff", "Exponential, 0.25s base, 2s cap"],
                ["Request timeout", "12 seconds"],
                ["Input budget", "4096 estimated tokens"],
                ["Completion budget", "512 tokens"],
            ],
            colWidths=[58 * mm, 106 * mm],
        ),
        Paragraph("Tracing and privacy", styles["SectionHeading"]),
        Paragraph(
            "JSONL traces record timestamps, provider/model, response-format "
            "metadata, attempt counts, validation categories, type mismatches, "
            "retry delays, and terminal outcomes. They do not record user input, "
            "response bodies, or API keys. The guardrail evidence command "
            "reproduces budget rejection, timeout/retry, step-limit, and "
            "quarantine events with a local fake client.",
            styles["BodyText"],
        ),
        Paragraph("Testing and reproducibility", styles["SectionHeading"]),
        Paragraph(
            "The pytest suite uses deterministic local responses to cover "
            "schema acceptance/rejection, strict request construction, repair "
            "feedback, failure quarantine, numeric-string rejection, fuzz "
            "improvement, timeouts, backoff, input-budget refusal, and the hard "
            "hop limit. Task 2–4 commands provide --demo modes; live calls require "
            "OPENAI_API_KEY in the process environment.",
            styles["BodyText"],
        ),
        Paragraph("Interpretation and limitations", styles["SectionHeading"]),
        Paragraph(
            "The fuzz benchmark measures recoverable formatting noise only: "
            "Markdown fences, surrounding prose, and trailing commas around "
            "otherwise valid JSON. It does not repair missing facts or invalid "
            "semantics. Input token counts use a documented characters-per-token "
            "estimate. Offline fixtures prove local behavior but do not validate "
            "current model availability, latency, cost, refusal modes, or all "
            "provider schema constraints. A production rollout should use an "
            "official tokenizer, live contract tests, trace-retention controls, "
            "and service-level monitoring.",
            styles["BodyText"],
        ),
        Paragraph("Submission status", styles["SectionHeading"]),
        Paragraph(
            "The source project, tests, traces, execution artifacts, README, "
            "architecture guide, and this generated PDF are local deliverables. "
            "Publishing a public GitHub repository and recording/uploading a "
            "Loom or YouTube demo require account access and user-controlled "
            "external actions, so those submission steps are not performed by "
            "this local build.",
            styles["BodyText"],
        ),
    ]
    doc.build(
        story,
        onFirstPage=_draw_page_number,
        onLaterPages=_draw_page_number,
    )
    return OUTPUT


def _draw_page_number(canvas, document) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawRightString(195 * mm, 10 * mm, f"Page {document.page}")
    canvas.restoreState()


def main() -> int:
    output = build_report()
    print(f"PDF report: {output.relative_to(ROOT)}")
    print(f"Size: {output.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
