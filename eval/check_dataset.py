"""Check that the eval dataset is sound before running the agent on it.

1. Every patch applies (reference patches + each bug patch).
2. On the reference solution every test suite passes (tickets 0-2 and all bug suites).
3. With each bug, its own suite fails (repeated --repeat times to catch flaky bugs).
   Other suites that also fail are listed: the agent only sees its own suite.

Needs Docker. Each variant is built and started on localhost:8080, one at a time.

    python eval/check_dataset.py [--bugs bug-03,bug-09] [--repeat 3] [--report eval/results/dataset-check.md]
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from dataset import Bug, DatasetError, all_test_dirs, build_variant, load_bugs, run_tests, start_service, stop_service


@dataclass
class Result:
    name: str
    ok: bool
    healthy: bool = False
    notes: list[str] = field(default_factory=list)


def check_patches(bugs: list[Bug], work: Path) -> list[Result]:
    results = [check_patch(None, work)]
    results += [check_patch(bug, work) for bug in bugs]
    return results


def check_patch(bug: Bug | None, work: Path) -> Result:
    name = bug.id if bug else "reference"
    try:
        build_variant(bug, work / "variant")
        return Result(name, True)
    except DatasetError as error:
        return Result(name, False, notes=[str(error)])


def check_reference(bugs: list[Bug], work: Path) -> Result:
    variant = build_variant(None, work / "variant")
    result = Result("reference", True)
    try:
        result.healthy = start_service(variant)
        for tests_dir in all_test_dirs(bugs):
            run = run_tests(tests_dir)
            print(f"  {tests_dir.name}: {run.summary}")
            if not run.passed:
                result.ok = False
                result.notes.append(f"{tests_dir.name} fails on the reference: {run.summary}")
    finally:
        stop_service(variant)
    return result


def check_bug(bug: Bug, bugs: list[Bug], work: Path, repeat: int) -> Result:
    variant = build_variant(bug, work / "variant")
    result = Result(bug.id, True)
    try:
        result.healthy = start_service(variant)
        for attempt in range(1, repeat + 1):
            run = run_tests(bug.tests_dir)
            print(f"  own suite, run {attempt}: {run.summary}")
            if run.passed:
                result.ok = False
                result.notes.append(f"run {attempt}: own suite {bug.tests_dir.name} passes, the bug is not caught")
        if result.healthy:
            result.notes += collateral_failures(bug, bugs)
        else:
            result.notes.append("service did not become healthy")
    finally:
        stop_service(variant)
    return result


def collateral_failures(bug: Bug, bugs: list[Bug]) -> list[str]:
    failing = []
    for tests_dir in all_test_dirs(bugs):
        if tests_dir != bug.tests_dir and not run_tests(tests_dir).passed:
            failing.append(tests_dir.name)
    return [f"also fails: {', '.join(failing)}"] if failing else []


def write_report(path: Path, patches: list[Result], checks: list[Result], repeat: int) -> None:
    lines = [
        f"# Dataset check — {date.today().isoformat()}",
        "",
        f"Produced by `eval/check_dataset.py --repeat {repeat}`.",
        "",
        "## Patches apply",
        "",
        *[f"- {r.name}: {'ok' if r.ok else 'FAIL — ' + '; '.join(r.notes)}" for r in patches],
        "",
        "## Tests",
        "",
        "| Variant | Expected | OK | Healthy | Notes |",
        "|---|---|---|---|---|",
    ]
    for r in checks:
        expected = "all suites pass" if r.name == "reference" else "own suite fails"
        lines.append(f"| {r.name} | {expected} | {'yes' if r.ok else 'NO'} | "
                     f"{'yes' if r.healthy else 'no'} | {'; '.join(r.notes)} |")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bugs", help="comma-separated bug ids (default: all)")
    parser.add_argument("--repeat", type=int, default=1, help="how often to run each bug's own suite")
    parser.add_argument("--skip-reference", action="store_true", help="do not start the reference solution")
    parser.add_argument("--report", type=Path, help="write a Markdown report here")
    args = parser.parse_args()

    bugs = load_bugs(args.bugs.split(",") if args.bugs else None)
    all_bugs = load_bugs()
    with tempfile.TemporaryDirectory(prefix="codementor-eval-") as tmp:
        work = Path(tmp)
        print("== patches")
        patches = check_patches(bugs, work)
        for r in patches:
            print(f"  {r.name}: {'ok' if r.ok else 'FAIL ' + '; '.join(r.notes)}")
        if not all(r.ok for r in patches):
            return 1

        checks = []
        if not args.skip_reference:
            print("== reference")
            checks.append(check_reference(all_bugs, work))
        for bug in bugs:
            print(f"== {bug.id} ({bug.category})")
            checks.append(check_bug(bug, all_bugs, work, args.repeat))
            print(f"  -> {'ok' if checks[-1].ok else 'FAIL'} {'; '.join(checks[-1].notes)}")

    if args.report:
        write_report(args.report, patches, checks, args.repeat)
    ok = all(r.ok for r in checks)
    print("dataset OK" if ok else "dataset has problems")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
