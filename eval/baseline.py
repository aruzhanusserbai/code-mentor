"""Baseline for the eval: the same model, without tool use and without the agent's system prompt.

One request with a plain "find the bug" prompt. The model gets the same inputs
the agent starts with (ticket, failing test output, ERROR lines of the service
log) plus every source file of the service, because it cannot read files itself.
No hint levels, no rule against giving the solution (DECISIONS.md, D32).
"""

from __future__ import annotations

from pathlib import Path

from agent.llm import LLMClient, LLMReply

SOURCE_SUFFIXES = {".java", ".yml", ".yaml", ".sql", ".properties"}
MAX_TEST_OUTPUT_CHARS = 6000
MAX_LOG_LINES = 40

PROMPT = "The tests of this Java/Spring Boot service fail. Find the bug: name the file and explain the cause."


def source_files(variant_dir: Path) -> list[Path]:
    root = variant_dir / "src" / "main"
    return sorted(path for path in root.rglob("*") if path.suffix in SOURCE_SUFFIXES)


def build_message(ticket_text: str, test_output: str, log_text: str, variant_dir: Path) -> str:
    error_lines = [line for line in log_text.splitlines() if "ERROR" in line or "Exception" in line]
    parts = [
        PROMPT,
        f"Ticket:\n{ticket_text}",
        f"Test output:\n{test_output[-MAX_TEST_OUTPUT_CHARS:]}",
        "Service log, ERROR lines:\n" + ("\n".join(error_lines[-MAX_LOG_LINES:]) or "(no ERROR lines)"),
    ]
    for path in source_files(variant_dir):
        relative = path.relative_to(variant_dir).as_posix()
        parts.append(f"File {relative}:\n{path.read_text(encoding='utf-8')}")
    return "\n\n".join(parts)


def ask(llm: LLMClient, message: str) -> LLMReply:
    """One request, no system prompt, no tools."""
    return llm.chat([{"role": "user", "content": message}], tools=None)
