"""End-to-end integration tests for the REST API.

These go through DRF's APIClient and hit the database, exercising
URL routing, viewset behavior, filtering, search, ordering, pagination
and authentication.
"""

from urllib.parse import urlparse

import pytest

from projects.models import Project


def _walk_pages(api_client, url):
    """Yield each page's `results` list, following DRF's `next` links."""
    while url:
        response = api_client.get(url)
        assert response.status_code == 200
        yield response.data["results"]
        next_url = response.data["next"]
        if not next_url:
            break
        parsed = urlparse(next_url)
        url = parsed.path + (f"?{parsed.query}" if parsed.query else "")


@pytest.mark.integration
@pytest.mark.django_db
class TestProjectListEndpoint:
    URL = "/api/projects/"

    def test_list_paginated(self, api_client, sample_projects):
        response = api_client.get(self.URL)
        assert response.status_code == 200
        assert response.data["count"] == 3
        assert "results" in response.data

    def test_filter_by_technology(self, api_client, sample_projects):
        response = api_client.get(self.URL, {"technology": "flask"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["name"] == "Beta"

    def test_search(self, api_client, sample_projects):
        response = api_client.get(self.URL, {"search": "Flask"})
        assert response.data["count"] == 1
        assert response.data["results"][0]["name"] == "Beta"

    def test_ordering_by_start_date_asc(self, api_client, sample_projects):
        names = [
            project["name"]
            for page in _walk_pages(api_client, f"{self.URL}?ordering=start_date")
            for project in page
        ]
        assert names == ["Beta", "Alpha", "Gamma"]


@pytest.mark.integration
@pytest.mark.django_db
class TestProjectRetrieveEndpoint:
    def test_returns_serialized_project(self, api_client, sample_projects):
        alpha = sample_projects["alpha"]
        response = api_client.get(f"/api/projects/{alpha.id}/")
        assert response.status_code == 200
        assert response.data["name"] == "Alpha"
        assert "Django" in response.data["technology_list"]

    def test_unknown_id_returns_404(self, api_client, db):
        response = api_client.get("/api/projects/99999/")
        assert response.status_code == 404


@pytest.mark.integration
@pytest.mark.django_db
class TestProjectWriteEndpoints:
    URL = "/api/projects/"

    def test_create_requires_auth(self, api_client):
        response = api_client.post(
            self.URL,
            {"name": "Delta", "start_date": "2024-01-01"},
            format="json",
        )
        assert response.status_code == 401

    def test_create_with_auth(self, auth_client):
        response = auth_client.post(
            self.URL,
            {
                "name": "Delta",
                "description": "x",
                "technologies": "Go",
                "start_date": "2024-01-01",
            },
            format="json",
        )
        assert response.status_code == 201
        assert Project.objects.filter(name="Delta").exists()

    def test_create_rejects_end_before_start(self, auth_client):
        response = auth_client.post(
            self.URL,
            {
                "name": "BadDates",
                "start_date": "2024-06-01",
                "end_date": "2024-01-01",
            },
            format="json",
        )
        assert response.status_code == 400
        assert "end_date" in response.data

    def test_delete_requires_auth(self, api_client, sample_projects):
        alpha = sample_projects["alpha"]
        response = api_client.delete(f"/api/projects/{alpha.id}/")
        assert response.status_code == 401

    def test_delete_with_auth(self, auth_client, sample_projects):
        alpha = sample_projects["alpha"]
        response = auth_client.delete(f"/api/projects/{alpha.id}/")
        assert response.status_code == 204
        assert not Project.objects.filter(pk=alpha.id).exists()


@pytest.mark.integration
@pytest.mark.django_db
def test_token_endpoint_returns_token(api_client, user):
    response = api_client.post(
        "/api/auth/token/",
        {"username": "alice", "password": "pw"},
        format="json",
    )
    assert response.status_code == 200
    assert "token" in response.data
