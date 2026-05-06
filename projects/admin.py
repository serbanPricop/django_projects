"""Django admin registration for the projects app.

The admin login at `/admin/login/` is also the login flow used by the
public-facing UI (the frontend's "Log in to manage" link points there).
"""

from django.contrib import admin

from projects.models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Default admin with name/date columns and a name/description/tech search."""

    list_display = ("name", "start_date", "end_date", "technologies")
    list_filter = ("start_date", "end_date")
    search_fields = ("name", "description", "technologies")
    ordering = ("-start_date",)
