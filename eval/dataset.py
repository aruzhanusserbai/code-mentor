"""The eval dataset: seeded bugs, how to build each buggy service, how to run it.

Used by check_dataset.py (is the dataset sound?) and run_eval.py (run the agent).
A "variant" is a copy of the template with patches applied:
- reference: template + eval/reference/ticket-0..2.patch (no known bugs);
- a ticket bug (patch: null): the reference without that ticket's patch;
- any other bug: the reference + eval/bugs/patches/<patch>.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "template"
REFERENCE_DIR = ROOT / "eval" / "reference"
BUGS_DIR = ROOT / "eval" / "bugs"
LABELS_FILE = BUGS_DIR / "labels.yaml"
REFERENCE_TICKETS = [0, 1, 2]

COMPOSE_PROJECT = "codementor-eval"
BASE_URL = "http://localhost:8080"
HEALTH_TIMEOUT_SECONDS = 180
PYTEST_TIMEOUT_SECONDS = 300


@dataclass
class Bug:
    id: str
    ticket: int
    patch: str | None
    category: str
    label: dict          # the full entry from labels.yaml

    @property
    def tests_dir(self) -> Path:
        return tests_dir_for(self.ticket)

    @property
    def tickets_dir(self) -> Path:
        """Directory with ticket-N.md for this bug (what the agent reads)."""
        return ROOT / "tickets" if self.ticket in REFERENCE_TICKETS else BUGS_DIR / "tickets"


class DatasetError(Exception):
    pass


def load_bugs(only: list[str] | None = None) -> list[Bug]:
    entries = yaml.safe_load(LABELS_FILE.read_text(encoding="utf-8"))["bugs"]
    bugs = [Bug(e["id"], e["ticket"], e["patch"], e["category"], e) for e in entries]
    if only:
        unknown = set(only) - {bug.id for bug in bugs}
        if unknown:
            raise DatasetError(f"unknown bug ids: {sorted(unknown)}")
        bugs = [bug for bug in bugs if bug.id in only]
    return bugs


def tests_dir_for(ticket: int) -> Path:
    if ticket in REFERENCE_TICKETS:
        return ROOT / "tests" / "tickets" / f"ticket_{ticket}"
    return BUGS_DIR / "tests" / f"ticket_{ticket}"


def all_test_dirs(bugs: list[Bug]) -> list[Path]:
    """Every ticket test suite: tickets 0-2 and the suite of each bug."""
    tickets = sorted(set(REFERENCE_TICKETS) | {bug.ticket for bug in bugs})
    return [tests_dir_for(ticket) for ticket in tickets]


def patches_for(bug: Bug | None) -> list[Path]:
    """Patches to apply to the template, in order. None means the reference solution."""
    patches = [
        REFERENCE_DIR / f"ticket-{ticket}.patch"
        for ticket in REFERENCE_TICKETS
        if bug is None or bug.patch is not None or ticket != bug.ticket
    ]
    if bug is not None and bug.patch is not None:
        patches.append(BUGS_DIR / "patches" / bug.patch)
    return patches


def build_variant(bug: Bug | None, target: Path) -> Path:
    """Copy the template to `target` and apply the patches. Raises DatasetError if one does not apply."""
    if target.resolve().is_relative_to(ROOT):
        # Inside this repository, git apply would resolve paths from the repository root.
        raise DatasetError(f"build variants outside the repository, not in {target}")
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(TEMPLATE_DIR, target, ignore=shutil.ignore_patterns("target", ".git"))
    for patch in patches_for(bug):
        result = run(["git", "apply", str(patch)], cwd=target)
        if result.returncode != 0:
            raise DatasetError(f"{patch.name} does not apply: {result.stderr.strip()}")
    return target


def start_service(variant_dir: Path) -> bool:
    """Build and start the variant with Docker Compose. Returns True if it became healthy."""
    stop_service(variant_dir)
    result = compose(variant_dir, "up", "-d", "--build")
    if result.returncode != 0:
        raise DatasetError(f"docker compose up failed:\n{result.stderr[-2000:]}")
    return wait_until_healthy(HEALTH_TIMEOUT_SECONDS)


def stop_service(variant_dir: Path) -> None:
    compose(variant_dir, "down", "-v", "--remove-orphans")


def service_logs(variant_dir: Path) -> str:
    return compose(variant_dir, "logs", "--no-color").stdout


def wait_until_healthy(timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if requests.get(f"{BASE_URL}/actuator/health", timeout=2).status_code == 200:
                return True
        except requests.RequestException:
            pass
        time.sleep(2)
    return False


@dataclass
class TestRun:
    tests_dir: Path
    passed: bool
    output: str

    @property
    def summary(self) -> str:
        """The last line of pytest output, e.g. '2 failed, 1 passed in 0.5s'."""
        lines = [line.strip(" =") for line in self.output.strip().splitlines() if line.strip()]
        return lines[-1] if lines else "(no output)"


def run_tests(tests_dir: Path) -> TestRun:
    command = [sys.executable, "-m", "pytest", str(tests_dir), "-v", "--tb=short", "-p", "no:cacheprovider"]
    env = {**os.environ, "CODEMENTOR_BASE_URL": BASE_URL}
    try:
        result = subprocess.run(command, capture_output=True, text=True, env=env, timeout=PYTEST_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return TestRun(tests_dir, False, f"pytest did not finish in {PYTEST_TIMEOUT_SECONDS}s")
    return TestRun(tests_dir, result.returncode == 0, result.stdout + result.stderr)


def compose(variant_dir: Path, *args: str) -> subprocess.CompletedProcess:
    return run(["docker", "compose", "-p", COMPOSE_PROJECT, *args], cwd=variant_dir)


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
