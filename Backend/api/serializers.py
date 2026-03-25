from rest_framework import serializers
from django.contrib.auth.models import User
from .models import WasteSubmission, UserProgress


class WasteSubmissionSerializer(serializers.ModelSerializer):
    points = serializers.ReadOnlyField()

    class Meta:
        model = WasteSubmission
        fields = ["id", "waste_type", "weight_kg", "date", "points"]

    def create(self, validated_data):
        user = self.context["request"].user
        return WasteSubmission.objects.create(user=user, **validated_data)


class UserSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"]
        )


class DashboardSerializer(serializers.Serializer):
    totalWeight = serializers.FloatField()
    totalPoints = serializers.FloatField()
    currentGoal = serializers.IntegerField()
    lastCompletedGoal = serializers.IntegerField()
    progress = serializers.FloatField()
    goalReached = serializers.BooleanField()
