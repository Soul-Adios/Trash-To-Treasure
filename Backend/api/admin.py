from django.contrib import admin
from .models import WasteSubmission, UserProgress


@admin.register(WasteSubmission)
class WasteSubmissionAdmin(admin.ModelAdmin):
    list_display = ("user", "waste_type", "weight_kg", "date", "points")
    list_filter = ("waste_type", "date")
    search_fields = ("user__username",)


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "current_goal", "last_completed_goal")
    search_fields = ("user__username",)
