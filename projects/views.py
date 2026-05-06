"""DRF views: the JSON CRUD viewset and the htmx HTML-fragment list view.

Both views share the same queryset, filterset, search/ordering backends,
and DRF pagination — kept in `PROJECT_LIST_BASE` so the JSON API and the
fragment endpoint can never drift out of sync.
"""

from rest_framework import viewsets

from projects.filters import ProjectFilter
from projects.models import Project
from projects.serializers import ProjectSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for Project.

    GET    /api/projects/        list (filter, search, ordering, pagination)
    POST   /api/projects/        create   (auth required)
    GET    /api/projects/{id}/   retrieve
    DELETE /api/projects/{id}/   delete   (auth required)

    Write endpoints are gated by IsAuthenticatedOrReadOnly (configured
    project-wide in settings.REST_FRAMEWORK).
    """

    serializer_class = ProjectSerializer
    queryset = Project.objects.all()
    filterset_class = ProjectFilter
    search_fields = ["name", "description", "technologies"]
    ordering_fields = ["start_date", "end_date", "name", "created_at"]
    ordering = ["-start_date"]
    http_method_names = ["get", "post", "delete"]
