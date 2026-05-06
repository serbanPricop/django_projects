"""django-filter FilterSet shared by the JSON API and the htmx fragment view."""

import django_filters

from projects.models import Project


class ProjectFilter(django_filters.FilterSet):
    """Rudimentary filtering for the project list endpoint.

    Examples:
        ?technology=Django                # case-insensitive substring on technologies
        ?start_date_after=2023-01-01      # projects starting on/after this date
        ?end_date_before=2024-12-31       # projects ending on/before this date
        ?ongoing=true                     # projects with no end_date
    """

    technology = django_filters.CharFilter(
        field_name="technologies", lookup_expr="icontains"
    )
    name = django_filters.CharFilter(field_name="name", lookup_expr="icontains")
    start_date_after = django_filters.DateFilter(
        field_name="start_date", lookup_expr="gte"
    )
    start_date_before = django_filters.DateFilter(
        field_name="start_date", lookup_expr="lte"
    )
    end_date_after = django_filters.DateFilter(
        field_name="end_date", lookup_expr="gte"
    )
    end_date_before = django_filters.DateFilter(
        field_name="end_date", lookup_expr="lte"
    )

    class Meta:
        model = Project
        fields = [
            "name",
            "technology",
            "start_date_after",
            "start_date_before",
            "end_date_after",
            "end_date_before",
        ]
