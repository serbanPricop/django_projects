"""`seed_projects` management command — populates a fresh DB with sample rows.

Idempotent: re-running it never duplicates rows because each sample is
keyed by `name` via `get_or_create`. Used by both local dev and the
Docker entrypoint (`docker-compose.yml` web service).
"""

from datetime import date

from django.core.management.base import BaseCommand

from projects.models import Project


SAMPLES = [
    {
        "name": "Personal Portfolio Site",
        "description": "Static portfolio built with vanilla JS and a Django REST API.",
        "technologies": "Django, Django REST Framework, SQLite, HTML, JavaScript",
        "start_date": date(2024, 1, 10),
        "end_date": date(2024, 3, 1),
    },
    {
        "name": "Indoor Maps Pipeline",
        "description": "Geospatial ETL pipeline that ingests CAD/IFC data and emits tile artifacts.",
        "technologies": "Python, Airflow, PostGIS, GeoPandas, Docker",
        "start_date": date(2023, 6, 1),
        "end_date": date(2024, 2, 15),
    },
    {
        "name": "Floor Plan Digitizer",
        "description": "ML service that detects rooms, doors and walls from raster floor plans.",
        "technologies": "PyTorch, FastAPI, OpenCV, Docker",
        "start_date": date(2025, 1, 5),
        "end_date": None,
    },
    {
        "name": "CTF Practice Lab",
        "description": "Self-hosted lab of vulnerable web apps for defensive training.",
        "technologies": "Docker, Nginx, Python",
        "start_date": date(2022, 9, 1),
        "end_date": date(2022, 12, 20),
    },
]


class Command(BaseCommand):
    """`uv run python manage.py seed_projects` — idempotent demo data loader."""

    help = "Populate the database with a few sample Project rows."

    def handle(self, *args, **options):
        created = 0
        for data in SAMPLES:
            # `get_or_create` keys on `name` so re-running the command
            # never produces duplicates and never overwrites existing edits.
            _, was_created = Project.objects.get_or_create(
                name=data["name"], defaults=data
            )
            created += int(was_created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeding done. Created {created} new project(s); "
                f"{Project.objects.count()} total."
            )
        )
