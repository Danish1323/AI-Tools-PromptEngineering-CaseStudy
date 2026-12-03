"""Command-line interface for querying the NovaCloud FAQ Knowledge Assistant."""

import argparse
from pathlib import Path
import sys

from faq_assistant.pipeline import FAQPipeline


def default_project_root() -> Path:
    """Resolve project root relative to this module."""
    return Path(__file__).resolve().parents[2]


def print_reply(reply, provider_name: str = "local_grounded") -> None:
    """Pretty-print a FinalAssistantReply to stdout."""
    print("\n" + "=" * 72)
    print(f"QUESTION : {reply.question}")
    print(f"PROVIDER : {provider_name} | OUTCOME: {reply.outcome.value} | ESCALATED: {reply.escalated}")
    print(f"CONF     : {reply.confidence_score:.4f} | GROUNDING: {reply.verification.grounding_score:.2f}")
    print("-" * 72)
    print(f"ANSWER:\n{reply.answer}")
    if reply.citations:
        print("\nCITATIONS:")
        for c in reply.citations:
            print(f"  - [{c.article_id}] {c.title} ({c.section}) -> {c.url}")
    if reply.escalated:
        print(f"\nESCALATION QUEUE : {reply.escalation_queue}")
        print(f"ESCALATION REASON: {reply.escalation_reason}")
        print(f"LOGGED AS KB GAP : {reply.logged_as_kb_gap}")
    print("=" * 72 + "\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Case Study #149 — NovaCloud AI-Powered FAQ Knowledge Assistant"
    )
    parser.add_argument(
        "-q", "--question", type=str, help="Single question to ask the FAQ assistant"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start an interactive Q&A loop",
    )
    parser.add_argument(
        "--kb-dir",
        type=Path,
        default=default_project_root() / "knowledge_base",
        help="Path to approved Markdown KB directory",
    )
    parser.add_argument(
        "--gap-log",
        type=Path,
        default=default_project_root() / "outputs" / "kb_gaps_log.jsonl",
        help="Path to unanswered/escalated KB gap log file",
    )
    args = parser.parse_args(argv)

    pipeline = FAQPipeline(kb_dir=args.kb_dir, gap_log_path=args.gap_log)

    provider_name = getattr(pipeline.llm, "provider_name", "custom")

    if args.question:
        reply = pipeline.answer_question(args.question)
        print_reply(reply, provider_name=provider_name)
        return 0

    if args.interactive:
        print(f"NovaCloud FAQ Assistant ready (provider: {provider_name}). Type 'exit' or 'quit' to stop.")
        while True:
            try:
                user_q = input("\nAsk a question > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGoodbye!")
                break
            if not user_q or user_q.lower() in {"exit", "quit"}:
                break
            reply = pipeline.answer_question(user_q)
            print_reply(reply, provider_name=provider_name)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
