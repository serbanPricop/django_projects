"""Unit tests for the Project model.

These tests exercise pure-Python logic on the model class. The
`technology_list` property does not touch the database, so the tests
are marked as `unit` and don't need `db`.
"""

from datetime import date

import pytest

from projects.models import Project


@pytest.mark.unit
def test_technology_list_splits_and_strips():
    project = Project(
        name="X",
        technologies=" Django , PostgreSQL,  React ",
        start_date=date(2024, 1, 1),
    )
    assert project.technology_list == ["Django", "PostgreSQL", "React"]


@pytest.mark.unit
def test_technology_list_empty_when_blank():
    project = Project(name="X", technologies="", start_date=date(2024, 1, 1))
    assert project.technology_list == []


@pytest.mark.unit
def test_technology_list_drops_empty_entries():
    project = Project(
        name="X", technologies="Django,, ,React", start_date=date(2024, 1, 1)
    )
    assert project.technology_list == ["Django", "React"]


@pytest.mark.unit
def test_str_returns_name():
    project = Project(name="My Cool Thing", start_date=date(2024, 1, 1))
    assert str(project) == "My Cool Thing"
