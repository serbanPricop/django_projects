"""URL routes for the projects app's JSON API.

Mounted under `/api/` by the project-level urls.py, so the registered
routes resolve to `/api/projects/` (list/create) and
`/api/projects/{pk}/` (retrieve/update/destroy). The basename
"project" is what `{% url 'project-detail' pk=... %}` resolves against
in templates.
"""

from rest_framework.routers import DefaultRouter

from projects.views import ProjectViewSet

router = DefaultRouter()
router.register(r"projects", ProjectViewSet, basename="project")

urlpatterns = router.urls
