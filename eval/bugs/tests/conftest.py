"""Eval bug tests reuse the fixtures and helpers of the ticket tests.

The tests are black-box, like the ticket tests: HTTP only, see template/CONTRACT.md.
"""

import sys
from pathlib import Path

TICKET_TESTS_DIR = Path(__file__).resolve().parents[3] / "tests" / "tickets"
sys.path.insert(0, str(TICKET_TESTS_DIR))

from fixtures import base_url  # noqa: E402,F401  (pytest finds fixtures by name in conftest)
