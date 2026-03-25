from django.db import models
from django.contrib.auth.models import User


class WasteSubmission(models.Model):
    WASTE_TYPES = [
        ("plastic", "Plastic"),
        ("organic", "Organic"),
        ("textile", "Textile"),
        ("ewaste", "E-Waste"),
        ("other", "Other"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    waste_type = models.CharField(max_length=20, choices=WASTE_TYPES)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)

    @property
    def points(self):
        return float(self.weight_kg)  # 1kg = 1 point

    def __str__(self):
        return f"{self.user.username} - {self.waste_type} ({self.weight_kg}kg)"


class UserProgress(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    current_goal = models.IntegerField(default=100)
    last_completed_goal = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} Progress (Goal: {self.current_goal})"
