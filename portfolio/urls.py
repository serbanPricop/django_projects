"""Project-level URL configuration.

Routes:
    /admin/             Django admin (also doubles as the public login flow)
    /api/...            JSON REST API (DRF), see projects.urls
    /api/auth/token/    DRF token-auth endpoint for non-browser clients
    /partials/projects/ HTML-fragment endpoint for the htmx frontend
    /                   htmx-driven frontend page
    /js/                Equivalent vanilla-JavaScript frontend page
"""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("projects.urls")),
    path("api/auth/token/", obtain_auth_token, name="api-token"),
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
]
