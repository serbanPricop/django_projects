"""Unit tests for ProjectSerializer validation.

`Serializer.is_valid()` does not require database access for these
inputs, so they're treated as unit tests.
"""

import pytest

from projects.serializers import ProjectSerializer


VALID_BASE = {
    "name": "Anything",
    "description": "x",
    "technologies": "Go",
    "start_date": "2024-01-01",
}


@pytest.mark.unit
def test_serializer_accepts_valid_payload():
    serializer = ProjectSerializer(data={**VALID_BASE, "end_date": "2024-06-01"})
    assert serializer.is_valid(), serializer.errors


@pytest.mark.unit
def test_serializer_accepts_missing_end_date():
    serializer = ProjectSerializer(data=VALID_BASE)
    assert serializer.is_valid(), serializer.errors


@pytest.mark.unit
def test_serializer_rejects_end_before_start():
    serializer = ProjectSerializer(
        data={**VALID_BASE, "start_date": "2024-06-01", "end_date": "2024-01-01"}
    )
    assert not serializer.is_valid()
    assert "end_date" in serializer.errors


@pytest.mark.unit
def test_serializer_requires_name_and_start_date():
    serializer = ProjectSerializer(data={"description": "missing fields"})
    assert not serializer.is_valid()
    assert "name" in serializer.errors
    assert "start_date" in serializer.errors
