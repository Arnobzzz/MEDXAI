"""Smoke tests for the medxai package skeleton."""

import medxai


def test_version_is_three_part_numeric():
    parts = medxai.__version__.split(".")
    assert len(parts) == 3
    assert all(part.isdigit() for part in parts)


def test_version_is_exported():
    assert "__version__" in medxai.__all__
    assert medxai.__version__
