"""Unit tests of the eval scripts: no network, no Docker."""

import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EVAL_DIR))  # the eval scripts import each other by module name
sys.path.insert(0, str(EVAL_DIR.parent))  # and the agent package
