"""Integration tests for ProjectFilter against the ORM.

These hit the real database so they exercise django-filter wiring,
SQL generation, and our model — but bypass the HTTP layer.
"""

from datetime import date

import pytest

from projects.filters import ProjectFilter
from projects.models import Project


@pytest.mark.integration
@pytest.mark.django_db
def test_filter_by_technology_substring(sample_projects):
    qs = ProjectFilter(
        {"technology": "flask"}, queryset=Project.objects.all()
    ).qs
    assert list(qs.values_list("name", flat=True)) == ["Beta"]


@pytest.mark.integration
@pytest.mark.django_db
def test_filter_start_date_range(sample_projects):
    qs = ProjectFilter(
        {"start_date_after": "2024-01-01", "start_date_before": "2024-12-31"},
        queryset=Project.objects.all(),
    ).qs
    assert list(qs.values_list("name", flat=True)) == ["Alpha"]


@pytest.mark.integration
@pytest.mark.django_db
def test_filter_name_substring(sample_projects):
    Project.objects.create(
        name="Alphabet", technologies="X", start_date=date(2020, 1, 1)
    )
    qs = ProjectFilter({"name": "alpha"}, queryset=Project.objects.all()).qs
    assert sorted(qs.values_list("name", flat=True)) == ["Alpha", "Alphabet"]
