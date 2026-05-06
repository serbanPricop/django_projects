"""Database models for the projects app."""

from django.db import models


class Project(models.Model):
    """A single portfolio entry.

    `end_date` is nullable: an empty value means the project is ongoing.
    `technologies` is stored as a flat comma-separated string for ease
    of search/filter; clients can use the derived `technology_list`
    property (also exposed by the serializer) to get a parsed list.
    """

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    technologies = models.CharField(
        max_length=500,
        blank=True,
        help_text="Comma-separated list of technologies (e.g. 'Django, PostgreSQL, React').",
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_date", "name"]

    def __str__(self) -> str:
        return self.name

    @property
    def technology_list(self) -> list[str]:
        """Parse `technologies` into a list, stripping whitespace and empties."""
        return [t.strip() for t in self.technologies.split(",") if t.strip()]
