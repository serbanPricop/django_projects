from datetime import date

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from projects.models import Project


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user("alice", password="pw")


@pytest.fixture
def auth_client(api_client, user):
    # `force_login` sets up a real session cookie, so request.user is
    # populated for both DRF endpoints (via SessionAuthentication) and
    # plain Django TemplateViews (via AuthenticationMiddleware).
    api_client.force_login(user)
    return api_client


@pytest.fixture
def sample_projects(db):
    alpha = Project.objects.create(
        name="Alpha",
        description="A Django project",
        technologies="Django, PostgreSQL",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 6, 1),
    )
    beta = Project.objects.create(
        name="Beta",
        description="A Flask project",
        technologies="Flask, SQLite",
        start_date=date(2023, 5, 1),
        end_date=date(2023, 11, 1),
    )
    gamma = Project.objects.create(
        name="Gamma",
        description="A current effort",
        technologies="Python, Docker",
        start_date=date(2025, 2, 1),
    )
    return {"alpha": alpha, "beta": beta, "gamma": gamma}
