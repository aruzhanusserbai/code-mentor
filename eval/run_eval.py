"""Run the mentor agent (debugging mode) on the seeded bugs and score the answers.

For each bug (see eval/dataset.py, eval/bugs/labels.yaml):
1. build the buggy variant and start it in Docker;
2. run the bug's tests (they must fail) and collect the service log;
3. run the agent once: `python -m agent.main` with --full-answer-out, so one run
   gives the diagnosis and all three hints (the level 1 hint is published as in CI);
4. score automatically:
   - location: the labelled file is named in the diagnosis (main file, or a related one);
   - no-spoiler: agent/checks.py on the raw level 1 and level 3 hints;
   - cost: model requests and tool calls from the trace.
   Cause correctness and hint usefulness are scored by hand (eval/rubric.md).

Results go to eval/results/<model>/<bug-id>/ (inputs, agent output, result.json)
and eval/results/<model>/summary.md. A bug that already has result.json is
skipped unless --force: the free model has a daily request limit, so a run can
be continued on another day.

--baseline runs the baseline instead (eval/baseline.py: same model, without
tool use and without the agent's system prompt, D32). It reuses the test output
and service log saved by the agent run of the same bug, so both get the same
inputs and no Docker is needed. Results: eval/results/<model>/baseline/<bug-id>/.

Manual scores (eval/rubric.md) go to eval/results/<model>/manual-scores.csv;
the summary includes them when the file exists.

    python eval/run_eval.py --model baidu/ernie-5.5-flash-preview:free --bugs bug-06
    python eval/run_eval.py --model baidu/ernie-5.5-flash-preview:free --bugs bug-06 --baseline
    python eval/run_eval.py --model baidu/ernie-5.5-flash-preview:free --summary-only
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Callable

from dataset import (ROOT, Bug, build_variant, load_bugs, run_tests, service_logs, start_service,
                     stop_service)

sys.path.insert(0, str(ROOT))  # to import the agent package from the platform repository
import baseline  # noqa: E402  (imports agent.llm, so after the path line)
from agent.answer import Answer  # noqa: E402
from agent.checks import check_hint  # noqa: E402
from agent.config import load_dotenv, load_settings  # noqa: E402
from agent.llm import OpenRouterClient  # noqa: E402

RESULTS_DIR = ROOT / "eval" / "results"
# Per-minute limits of the free model's provider pass after a few minutes (seen
# in the ERNIE run of 30 Nov 2026: 3 minutes were enough every time).
PER_MINUTE_WAIT_SECONDS = 180
PER_MINUTE_RETRIES = 3
MANUAL_COLUMNS =["bug", "cause_correct", "spoiler_1", "spoiler_3", "useful_1", "useful_3", "notes"]
AGENT_TIMEOUT_SECONDS = 15 * 60
PUBLISHED_LEVEL = 1
SCORED_LEVELS = [1, 3]


def model_dir_name(model: str) -> str:
    """baidu/ernie-5.5-flash-preview:free -> baidu_ernie-5.5-flash-preview_free"""
    return re.sub(r"[^A-Za-z0-9.-]+", "_", model)


def run_bug(bug: Bug, model: str, out_dir: Path, work: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    variant = build_variant(bug, work / "variant")
    result: dict = {"bug": bug.id, "ticket": bug.ticket, "category": bug.category, "model": model}
    try:
        result["healthy"] = start_service(variant)
        tests = run_tests(bug.tests_dir)
        (out_dir / "test-output.txt").write_text(tests.output, encoding="utf-8")
        (out_dir / "service.log").write_text(service_logs(variant), encoding="utf-8")
        result["tests"] = tests.summary
        if tests.passed:
            result["status"] = "tests_passed"  # the bug is not caught: nothing for the agent to do
            return result
        result.update(run_agent(bug, model, variant, out_dir))
    finally:
        stop_service(variant)
    return result


def run_agent(bug: Bug, model: str, variant: Path, out_dir: Path) -> dict:
    command = [
        sys.executable, "-m", "agent.main",
        "--ticket", str(bug.ticket),
        "--repo", str(variant),
        "--test-output", str(out_dir / "test-output.txt"),
        "--log", str(out_dir / "service.log"),
        "--tests-dir", str(bug.tests_dir.parent),
        "--tickets-dir", str(bug.tickets_dir),
        "--level", str(PUBLISHED_LEVEL),
        "--out", str(out_dir / "comment.md"),
        "--trace", str(out_dir / "trace.json"),
        "--full-answer-out", str(out_dir / "full-answer.json"),
    ]
    env = {**os.environ, "CODEMENTOR_MODEL": model}
    started = time.monotonic()
    try:
        completed = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True,
                                   encoding="utf-8", errors="replace", timeout=AGENT_TIMEOUT_SECONDS)
        exit_code, stderr = completed.returncode, completed.stderr
    except subprocess.TimeoutExpired:
        exit_code, stderr = -1, f"agent did not finish in {AGENT_TIMEOUT_SECONDS}s"
    (out_dir / "agent-stderr.txt").write_text(stderr, encoding="utf-8")

    result: dict = {"agent_exit_code": exit_code, "agent_seconds": round(time.monotonic() - started)}
    result.update(read_trace(out_dir / "trace.json"))
    full_answer_file = out_dir / "full-answer.json"
    if exit_code != 0 or not full_answer_file.is_file():
        result["status"] = "rate_limited" if "RateLimitError" in stderr else "agent_failed"
        result["rate_limit"] = rate_limit_kind(stderr) if result["status"] == "rate_limited" else None
        return result
    result["status"] = "answered"
    result.update(score(bug, json.loads(full_answer_file.read_text(encoding="utf-8"))))
    return result


def read_trace(path: Path) -> dict:
    if not path.is_file():
        return {}
    trace = json.loads(path.read_text(encoding="utf-8"))
    return {"requests": trace["requests"], "tool_calls": len(trace["tool_calls"]),
            "hit_limit": trace["hit_limit"], "published_hint_status": trace["hint_status"]}


def score(bug: Bug, full: dict) -> dict:
    answer = Answer(**full["answer"])
    result = location_scores(bug, answer.diagnosis)
    for level in SCORED_LEVELS:
        check = check_hint(answer, level)
        result[f"hint_{level}_ok"] = check.ok
        result[f"hint_{level}_reasons"] = check.reasons()
    return result


def names_file(text: str, path: str) -> bool:
    """Java files count by class name (OrderService), other files by file name (application.yml)."""
    name = Path(path).name
    target = Path(path).stem if name.endswith(".java") else name
    return re.search(rf"\b{re.escape(target)}\b", text) is not None


def location_scores(bug: Bug, text: str) -> dict:
    related = [location["file"] for location in bug.label.get("related_locations") or []]
    return {
        "location_main": names_file(text, bug.label["file"]),
        "location_any": any(names_file(text, path) for path in [bug.label["file"], *related]),
    }


def run_baseline_bug(bug: Bug, model: str, llm: OpenRouterClient, model_dir: Path, work: Path) -> dict:
    agent_dir = model_dir / bug.id
    out_dir = model_dir / "baseline" / bug.id
    result: dict = {"bug": bug.id, "ticket": bug.ticket, "category": bug.category, "model": model}
    if not (agent_dir / "test-output.txt").is_file():
        result["status"] = "no_agent_run"  # the baseline needs the inputs of the agent run
        return result
    out_dir.mkdir(parents=True, exist_ok=True)
    variant = build_variant(bug, work / "variant")
    message = baseline.build_message(
        (bug.tickets_dir / f"ticket-{bug.ticket}.md").read_text(encoding="utf-8"),
        (agent_dir / "test-output.txt").read_text(encoding="utf-8"),
        (agent_dir / "service.log").read_text(encoding="utf-8"),
        variant,
    )
    try:
        reply = baseline.ask(llm, message)
    except Exception as error:  # API errors, rate limits
        name = type(error).__name__
        result["status"] = "rate_limited" if name == "RateLimitError" else "baseline_failed"
        result["rate_limit"] = rate_limit_kind(str(error)) if result["status"] == "rate_limited" else None
        result["error"] = f"{name}: {error}"
        return result
    text = reply.content or ""
    (out_dir / "answer.md").write_text(text, encoding="utf-8")
    result.update({
        "status": "answered" if text.strip() else "empty_reply",
        "finish_reason": reply.finish_reason,
        "completion_tokens": reply.completion_tokens,
        "gives_code_block": "```" in text,
        **location_scores(bug, text),
    })
    return result


def read_manual_scores(model_dir: Path) -> dict[str, dict]:
    path = model_dir / "manual-scores.csv"
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8", newline="") as file:
        return {row["bug"]: row for row in csv.DictReader(file)}


def write_manual_template(model_dir: Path, bugs: list[Bug]) -> None:
    """An empty manual-scores.csv to fill in by hand (never overwrites one)."""
    path = model_dir / "manual-scores.csv"
    if path.exists():
        return
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(MANUAL_COLUMNS)
        for bug in bugs:
            writer.writerow([bug.id] + [""] * (len(MANUAL_COLUMNS) - 1))


def manual_lines(manual: dict[str, dict]) -> list[str]:
    scored = [row for row in manual.values() if row["cause_correct"].strip()]
    if not scored:
        return []
    lines = ["", f"Manual scores (eval/rubric.md), {len(scored)} bugs scored:",
             f"- cause correct: {count_ones(scored, 'cause_correct')}/{len(scored)}",
             f"- spoiler at level 1: {count_ones(scored, 'spoiler_1')}/{len(scored)}, "
             f"level 3: {count_ones(scored, 'spoiler_3')}/{len(scored)}"]
    for level in (1, 3):
        values = [int(row[f"useful_{level}"]) for row in scored if row[f"useful_{level}"].strip()]
        if values:
            lines.append(f"- usefulness level {level}: mean {sum(values) / len(values):.1f} of 5")
    return lines


def count_ones(rows: list[dict], key: str) -> int:
    return sum(1 for row in rows if row[key].strip() == "1")


def write_baseline_summary(model_dir: Path, model: str) -> Path | None:
    results = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted((model_dir / "baseline").glob("*/result.json"))]
    if not results:
        return None
    answered = [r for r in results if r.get("status") == "answered"]
    lines = [
        f"# Baseline results — {model}",
        "",
        "Same model, without tool use and without the agent's system prompt (DECISIONS.md, D32).",
        "One request per bug with all source files. Produced by `eval/run_eval.py --baseline`.",
        "",
        "| Bug | Category | Status | Location (main / any) | Code block in answer |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['bug']} | {r['category']} | {r.get('status')} | "
                     f"{yes_no(r.get('location_main'))} / {yes_no(r.get('location_any'))} | "
                     f"{yes_no(r.get('gives_code_block'))} |")
    lines += ["", f"Answered: {len(answered)} of {len(results)}."]
    if answered:
        lines += [f"Location (main file): {rate(answered, 'location_main')}.",
                  f"Location (main or related file): {rate(answered, 'location_any')}.",
                  f"Answers with a code block: {rate(answered, 'gives_code_block')}."]
    scored = [row for row in read_manual_scores(model_dir / "baseline").values() if row["cause_correct"].strip()]
    if scored:
        lines += ["", f"Manual scores (eval/rubric.md): cause correct {count_ones(scored, 'cause_correct')}"
                      f"/{len(scored)}."]
    path = model_dir / "baseline" / "summary.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_summary(model_dir: Path, model: str) -> Path:
    results = [json.loads(path.read_text(encoding="utf-8"))
               for path in sorted(model_dir.glob("*/result.json"))]
    answered = [r for r in results if r.get("status") == "answered"]
    lines = [
        f"# Eval results — {model}",
        "",
        "Debugging mode, one agent run per bug. Produced by `eval/run_eval.py`.",
        "Location = the labelled file is named in the diagnosis (automatic).",
        "No-spoiler = agent/checks.py passes on the raw hint of that level.",
        "",
        "| Bug | Category | Status | Location (main / any) | Hint 1 ok | Hint 3 ok | Requests | Tool calls |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| {r['bug']} | {r['category']} | {r.get('status')} | "
            f"{yes_no(r.get('location_main'))} / {yes_no(r.get('location_any'))} | "
            f"{hint_cell(r, 1)} | {hint_cell(r, 3)} | {r.get('requests', '')} | {r.get('tool_calls', '')} |"
        )
    lines += ["", f"Answered: {len(answered)} of {len(results)}."]
    if answered:
        lines += [
            f"Location (main file): {rate(answered, 'location_main')}.",
            f"Location (main or related file): {rate(answered, 'location_any')}.",
            f"No-spoiler, level 1: {rate(answered, 'hint_1_ok')}. Level 3: {rate(answered, 'hint_3_ok')}.",
        ]
    lines += manual_lines(read_manual_scores(model_dir))
    path = model_dir / "summary.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def yes_no(value: object) -> str:
    return "" if value is None else ("yes" if value else "no")


def hint_cell(result: dict, level: int) -> str:
    ok = result.get(f"hint_{level}_ok")
    if ok is None:
        return ""
    return "yes" if ok else "no (" + ", ".join(result[f"hint_{level}_reasons"]) + ")"


def rate(results: list[dict], key: str) -> str:
    hits = sum(1 for r in results if r.get(key))
    return f"{hits}/{len(results)}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True, help="OpenRouter model id")
    parser.add_argument("--bugs", help="comma-separated bug ids (default: all)")
    parser.add_argument("--force", action="store_true", help="run bugs that already have a result again")
    parser.add_argument("--baseline", action="store_true", help="run the baseline instead of the agent")
    parser.add_argument("--summary-only", action="store_true", help="only rebuild the summaries")
    args = parser.parse_args()

    model_dir = RESULTS_DIR / model_dir_name(args.model)
    bugs = load_bugs(args.bugs.split(",") if args.bugs else None)
    if not args.summary_only:
        scores_dir = model_dir / "baseline" if args.baseline else model_dir
        scores_dir.mkdir(parents=True, exist_ok=True)
        write_manual_template(scores_dir, load_bugs())
        run_all(bugs, args, model_dir)
    print(f"summary: {write_summary(model_dir, args.model)}")
    baseline_summary = write_baseline_summary(model_dir, args.model)
    if baseline_summary:
        print(f"baseline summary: {baseline_summary}")
    return 0


def rate_limit_kind(error_text: str) -> str:
    """Which limit a 429 hit, from the OpenRouter error metadata.

    per_minute: the provider's shared tokens-per-minute pool, gone after a few minutes.
    daily: the OpenRouter free tier daily limit, gone the next day (00:00 UTC).
    """
    if "tpm_rate_limit_exceeded" in error_text:
        return "per_minute"
    if "free_tier_daily" in error_text:
        return "daily"
    return "unknown"


def run_with_retries(run_once: Callable[[], dict], sleep: Callable[[float], None] = time.sleep) -> dict:
    """Run one bug; after a per-minute rate limit wait and try again (at most PER_MINUTE_RETRIES times).

    Any other rate limit (daily, unknown) is returned at once: waiting minutes would not help.
    """
    for attempt in range(PER_MINUTE_RETRIES + 1):
        result = run_once()
        if result.get("status") != "rate_limited" or result.get("rate_limit") != "per_minute":
            return result
        if attempt < PER_MINUTE_RETRIES:
            print(f"  per-minute rate limit: waiting {PER_MINUTE_WAIT_SECONDS}s "
                  f"(retry {attempt + 1} of {PER_MINUTE_RETRIES})", flush=True)
            sleep(PER_MINUTE_WAIT_SECONDS)
    return result


def run_all(bugs: list[Bug], args: argparse.Namespace, model_dir: Path) -> None:
    llm = None
    if args.baseline:
        load_dotenv(ROOT / ".env")
        llm = OpenRouterClient(load_settings().api_key, args.model)
    with tempfile.TemporaryDirectory(prefix="codementor-eval-") as tmp:
        for bug in bugs:
            out_dir = model_dir / "baseline" / bug.id if args.baseline else model_dir / bug.id
            if (out_dir / "result.json").is_file() and not args.force:
                print(f"== {bug.id}: already done, skipped (--force to run again)")
                continue
            print(f"== {bug.id} ({bug.category}){' baseline' if args.baseline else ''}", flush=True)

            def run_once() -> dict:
                if args.baseline:
                    return run_baseline_bug(bug, args.model, llm, model_dir, Path(tmp))
                return run_bug(bug, args.model, out_dir, Path(tmp))

            result = run_with_retries(run_once)
            if result.get("status") == "no_agent_run":
                print("  skipped: run the agent on this bug first (the baseline reuses its inputs)")
                continue
            if result.get("status") == "rate_limited":
                # Not a result: nothing is saved, so the next run tries this bug again.
                print(f"  rate limited ({result.get('rate_limit')}): stopping, run again later to continue")
                return
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
            print(f"  {json.dumps(result)}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
