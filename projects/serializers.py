"""DRF serializers for the projects app."""

from datetime import date

from rest_framework import serializers

from projects.models import Project


class ProjectSerializer(serializers.ModelSerializer):
    """Serializer for the Project model.

    Exposes a derived read-only `technology_list` so API clients don't
    have to re-parse the comma-separated `technologies` field. Cross-field
    validation enforces `end_date >= start_date` when both are set.
    """

    technology_list = serializers.ListField(
        child=serializers.CharField(), read_only=True
    )
    end_date = serializers.DateField(required=False, allow_null=True)

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "description",
            "technologies",
            "technology_list",
            "start_date",
            "end_date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "technology_list"]

    def validate_start_date(self, value):
        # Only enforce "must be in the past" when start_date is actually
        # being set or changed
        if value >= date.today():
            raise serializers.ValidationError("start_date must be in the past.")
        return value

    def validate(self, attrs):
        """Cross-field validation: if end_date is set, it must be on or after start_date."""
        start = attrs.get("start_date")
        end = attrs.get("end_date", None)
        if end is not None and end < start:
            raise serializers.ValidationError(
                {"end_date": "end_date must be on or after start_date."}
            )
        return attrs
