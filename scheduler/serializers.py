from rest_framework import serializers
from .models import Job


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job
        fields = "__all__"

    def validate(self, data):

        schedule_type = data.get("schedule_type")
        run_at = data.get("run_at")
        interval = data.get("interval_seconds")

        if schedule_type == "one_time":
            if not run_at:
                raise serializers.ValidationError("run_at required")

        if schedule_type == "interval":
            if not interval or interval <= 0:
                raise serializers.ValidationError("interval_seconds must be > 0")

        return data