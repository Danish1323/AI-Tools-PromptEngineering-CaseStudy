"""Automated RAG, Routing, Faithfulness, and Citation Verification Evaluator."""

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

import xlsxwriter

from faq_assistant.pipeline import FAQPipeline


def evaluate_suite(
    pipeline: FAQPipeline,
    test_cases: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Run all test cases through the FAQPipeline and compute quantitative metrics."""
    case_results: List[Dict[str, Any]] = []

    retrieval_targets = 0
    hits_at_k = 0
    mrr_sum = 0.0
    routing_correct = 0
    escalation_correct = 0
    citation_valid_cases = 0
    answerable_cases = 0
    fact_checks_passed = 0
    hallucination_count = 0

    for tc in test_cases:
        reply = pipeline.answer_question(tc["question"], log_gaps=True)
        retrieved_ids = list(dict.fromkeys(r.chunk.article_id for r in reply.retrieved_chunks))
        expected_articles = tc.get("expected_articles", [])

        # Retrieval Recall & MRR (only meaningful when expected_articles is non-empty)
        hit = False
        rr = 0.0
        if expected_articles:
            retrieval_targets += 1
            hit = all(art in retrieved_ids for art in expected_articles)
            if hit:
                hits_at_k += 1
            for rank, art_id in enumerate(retrieved_ids, start=1):
                if art_id in expected_articles:
                    rr = 1.0 / rank
                    break
            mrr_sum += rr

        acceptable = tc.get("acceptable_outcomes", [tc["expected_outcome"]])
        route_ok = reply.outcome.value in acceptable
        esc_ok = reply.escalated == tc["expected_escalated"]
        if route_ok:
            routing_correct += 1
        if esc_ok:
            escalation_correct += 1

        # Citation integrity check
        cite_ok = True
        if not reply.escalated:
            cite_ok = bool(reply.citations) and reply.verification.citation_integrity_ok
            if not reply.verification.passed:
                hallucination_count += 1
        if cite_ok:
            citation_valid_cases += 1

        # Required factual checks for answerable / targeted outputs (markdown bold stripped)
        required_facts = tc.get("required_facts", [])
        answer_norm = reply.answer.replace("**", "").lower()
        facts_ok = True
        for fact in required_facts:
            if isinstance(fact, list):
                if not any(alt.lower() in answer_norm for alt in fact):
                    facts_ok = False
                    break
            elif fact.lower() not in answer_norm:
                facts_ok = False
                break
        if tc["category"] == "answerable":
            answerable_cases += 1
            if facts_ok:
                fact_checks_passed += 1

        overall_pass = route_ok and esc_ok and cite_ok and facts_ok

        case_results.append(
            {
                "id": tc["id"],
                "category": tc["category"],
                "question": tc["question"],
                "expected_outcome": tc["expected_outcome"],
                "actual_outcome": reply.outcome.value,
                "expected_escalated": tc["expected_escalated"],
                "actual_escalated": reply.escalated,
                "retrieved_articles": retrieved_ids,
                "expected_articles": expected_articles,
                "retrieval_hit": hit if expected_articles else None,
                "reciprocal_rank": round(rr, 4) if expected_articles else None,
                "confidence_score": reply.confidence_score,
                "grounding_score": reply.verification.grounding_score,
                "citations": [
                    f"[{c.article_id}] {c.title} ({c.url})" for c in reply.citations
                ],
                "citation_ok": cite_ok,
                "facts_ok": facts_ok,
                "overall_pass": overall_pass,
                "answer_preview": reply.answer[:240],
                "escalation_queue": reply.escalation_queue or "",
                "escalation_reason": reply.escalation_reason or "",
            }
        )

    total = len(test_cases)
    summary = {
        "total_cases": total,
        "overall_pass_count": sum(1 for r in case_results if r["overall_pass"]),
        "overall_pass_rate": round(sum(1 for r in case_results if r["overall_pass"]) / max(1, total), 4),
        "routing_accuracy": round(routing_correct / max(1, total), 4),
        "escalation_accuracy": round(escalation_correct / max(1, total), 4),
        "retrieval_hit_rate_at_k": round(hits_at_k / max(1, retrieval_targets), 4),
        "retrieval_mrr": round(mrr_sum / max(1, retrieval_targets), 4),
        "answerable_fact_accuracy": round(fact_checks_passed / max(1, answerable_cases), 4),
        "citation_integrity_rate": round(citation_valid_cases / max(1, total), 4),
        "hallucination_count": hallucination_count,
    }
    return {"summary": summary, "cases": case_results}


def write_markdown_verification_sheet(report: Dict[str, Any], out_path: Path) -> None:
    """Write Deliverable 4 as a clean human-readable Markdown verification sheet."""
    s = report["summary"]
    lines = [
        "# Deliverable 4: Accuracy & Citation Verification Sheet",
        "",
        "## Executive Metrics Summary",
        "",
        "| Metric | Score | Target |",
        "| :--- | :--- | :--- |",
        f"| **Total Test Cases Executed** | {s['total_cases']} | 24 |",
        f"| **Overall Pass Rate** | {s['overall_pass_rate']*100:.1f}% ({s['overall_pass_count']}/{s['total_cases']}) | >= 95% |",
        f"| **Outcome Routing Accuracy** | {s['routing_accuracy']*100:.1f}% | >= 95% |",
        f"| **Escalation Boundary Accuracy** | {s['escalation_accuracy']*100:.1f}% | 100% |",
        f"| **Retrieval Hit Rate @ K=4** | {s['retrieval_hit_rate_at_k']*100:.1f}% | >= 90% |",
        f"| **Retrieval MRR** | {s['retrieval_mrr']:.4f} | >= 0.85 |",
        f"| **Answerable Key-Fact Accuracy** | {s['answerable_fact_accuracy']*100:.1f}% | 100% |",
        f"| **Citation Integrity Rate** | {s['citation_integrity_rate']*100:.1f}% | 100% |",
        f"| **Fabricated Claims / Hallucinations** | {s['hallucination_count']} | 0 |",
        "",
        "## Per-Case Verification Audit Table",
        "",
        "| ID | Category | Expected Outcome | Actual Outcome | Confidence | Grounding | Citations | Pass |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for r in report["cases"]:
        cites = "; ".join(r["citations"]) if r["citations"] else "None (Escalated)"
        status = "PASS" if r["overall_pass"] else "FAIL"
        lines.append(
            f"| {r['id']} | `{r['category']}` | `{r['expected_outcome']}` | "
            f"`{r['actual_outcome']}` | {r['confidence_score']:.3f} | "
            f"{r['grounding_score']:.2f} | {cites} | **{status}** |"
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_excel_verification_sheet(
    report: Dict[str, Any],
    gap_log_path: Path,
    out_path: Path,
) -> None:
    """Write Deliverable 4 as a formatted multi-sheet Excel workbook (.xlsx)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    workbook = xlsxwriter.Workbook(str(out_path))

    header_fmt = workbook.add_format(
        {"bold": True, "bg_color": "#1E293B", "font_color": "#FFFFFF", "border": 1}
    )
    pass_fmt = workbook.add_format({"bold": True, "bg_color": "#DCFCE7", "font_color": "#166534", "border": 1})
    fail_fmt = workbook.add_format({"bold": True, "bg_color": "#FEE2E2", "font_color": "#991B1B", "border": 1})
    cell_fmt = workbook.add_format({"border": 1, "text_wrap": True, "valign": "top"})
    pct_fmt = workbook.add_format({"border": 1, "num_format": "0.0%"})

    # Sheet 1: Summary
    ws_sum = workbook.add_worksheet("Executive Summary")
    ws_sum.set_column(0, 0, 34)
    ws_sum.set_column(1, 1, 18)
    ws_sum.write_row(0, 0, ["Evaluation Metric", "Value"], header_fmt)
    s = report["summary"]
    rows = [
        ("Total Test Cases", s["total_cases"], cell_fmt),
        ("Overall Pass Count", s["overall_pass_count"], cell_fmt),
        ("Overall Pass Rate", s["overall_pass_rate"], pct_fmt),
        ("Routing Accuracy", s["routing_accuracy"], pct_fmt),
        ("Escalation Accuracy", s["escalation_accuracy"], pct_fmt),
        ("Retrieval Hit Rate @ K=4", s["retrieval_hit_rate_at_k"], pct_fmt),
        ("Retrieval MRR", s["retrieval_mrr"], cell_fmt),
        ("Answerable Fact Accuracy", s["answerable_fact_accuracy"], pct_fmt),
        ("Citation Integrity Rate", s["citation_integrity_rate"], pct_fmt),
        ("Hallucination Count", s["hallucination_count"], cell_fmt),
    ]
    for idx, (label, val, fmt) in enumerate(rows, start=1):
        ws_sum.write(idx, 0, label, cell_fmt)
        ws_sum.write(idx, 1, val, fmt)

    # Sheet 2: Case-by-Case Verification
    ws_cases = workbook.add_worksheet("Verification Matrix")
    headers = [
        "Case ID", "Category", "Question", "Expected Outcome", "Actual Outcome",
        "Escalated", "Retrieved Articles", "Confidence", "Grounding",
        "Citations", "Answer Preview", "Escalation Queue", "Status",
    ]
    widths = [10, 22, 42, 24, 24, 11, 18, 12, 12, 36, 48, 26, 10]
    for col, w in enumerate(widths):
        ws_cases.set_column(col, col, w)
    ws_cases.write_row(0, 0, headers, header_fmt)

    for row_idx, r in enumerate(report["cases"], start=1):
        ws_cases.write(row_idx, 0, r["id"], cell_fmt)
        ws_cases.write(row_idx, 1, r["category"], cell_fmt)
        ws_cases.write(row_idx, 2, r["question"], cell_fmt)
        ws_cases.write(row_idx, 3, r["expected_outcome"], cell_fmt)
        ws_cases.write(row_idx, 4, r["actual_outcome"], cell_fmt)
        ws_cases.write(row_idx, 5, str(r["actual_escalated"]), cell_fmt)
        ws_cases.write(row_idx, 6, ", ".join(r["retrieved_articles"]), cell_fmt)
        ws_cases.write(row_idx, 7, r["confidence_score"], cell_fmt)
        ws_cases.write(row_idx, 8, r["grounding_score"], cell_fmt)
        ws_cases.write(row_idx, 9, "\n".join(r["citations"]), cell_fmt)
        ws_cases.write(row_idx, 10, r["answer_preview"], cell_fmt)
        ws_cases.write(row_idx, 11, r["escalation_queue"], cell_fmt)
        ws_cases.write(
            row_idx,
            12,
            "PASS" if r["overall_pass"] else "FAIL",
            pass_fmt if r["overall_pass"] else fail_fmt,
        )

    # Sheet 3: KB Gaps Logged
    ws_gaps = workbook.add_worksheet("KB Gaps Captured")
    gap_headers = ["Timestamp UTC", "Question", "Outcome", "Reason", "Top Candidates", "Recommended KB Action"]
    for col, w in enumerate([24, 42, 24, 36, 18, 42]):
        ws_gaps.set_column(col, col, w)
    ws_gaps.write_row(0, 0, gap_headers, header_fmt)

    if gap_log_path.exists():
        lines = [ln for ln in gap_log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        for row_idx, line in enumerate(lines, start=1):
            rec = json.loads(line)
            ws_gaps.write(row_idx, 0, rec["timestamp_utc"], cell_fmt)
            ws_gaps.write(row_idx, 1, rec["question"], cell_fmt)
            ws_gaps.write(row_idx, 2, rec["outcome"], cell_fmt)
            ws_gaps.write(row_idx, 3, rec["reason"], cell_fmt)
            ws_gaps.write(row_idx, 4, ", ".join(rec["top_candidate_articles"]), cell_fmt)
            ws_gaps.write(row_idx, 5, rec["recommended_kb_action"], cell_fmt)

    workbook.close()


def main() -> int:
    root = Path(__file__).resolve().parents[2]
    kb_dir = root / "knowledge_base"
    gap_log = root / "outputs" / "kb_gaps_log.jsonl"
    if gap_log.exists():
        gap_log.unlink()  # Start with a clean log per full benchmark evaluation

    test_cases = json.loads((root / "evals" / "test_cases.json").read_text(encoding="utf-8"))
    pipeline = FAQPipeline(kb_dir=kb_dir, gap_log_path=gap_log)
    report = evaluate_suite(pipeline, test_cases)

    eval_json = root / "outputs" / "eval_results.json"
    eval_json.parent.mkdir(parents=True, exist_ok=True)
    eval_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    md_sheet = root / "deliverables" / "04_accuracy_and_citation_verification_sheet.md"
    xlsx_sheet = root / "deliverables" / "04_accuracy_and_citation_verification_sheet.xlsx"
    write_markdown_verification_sheet(report, md_sheet)
    write_excel_verification_sheet(report, gap_log, xlsx_sheet)

    print(json.dumps(report["summary"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
