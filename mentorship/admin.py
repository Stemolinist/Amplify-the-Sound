from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    AvailabilitySlot,
    Booking,
    LessonNote,
    MentorProfile,
    Suggestion,
    User,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "first_name", "last_name", "is_staff")
    list_filter = ("role", "is_staff", "is_superuser")
    fieldsets = BaseUserAdmin.fieldsets + (("Program role", {"fields": ("role",)}),)


@admin.register(MentorProfile)
class MentorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "instruments", "grade")
    search_fields = ("user__username", "user__first_name", "instruments")


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ("mentor", "start", "end", "location", "is_booked")
    list_filter = ("location",)
    date_hierarchy = "start"


class LessonNoteInline(admin.TabularInline):
    model = LessonNote
    extra = 0
    readonly_fields = ("author", "created_at")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("student_name", "slot", "booked_by", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("student_name", "booked_by__username")
    inlines = [LessonNoteInline]


@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ("student_name", "instrument", "teacher", "resolved", "created_at")
    list_filter = ("resolved", "instrument")
    search_fields = ("student_name",)


@admin.register(LessonNote)
class LessonNoteAdmin(admin.ModelAdmin):
    list_display = ("booking", "author", "created_at")
