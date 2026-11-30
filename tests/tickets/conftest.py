"""Makes the shared fixtures from fixtures.py available to the ticket tests."""

from fixtures import base_url  # noqa: F401  (pytest finds fixtures by name in conftest)
