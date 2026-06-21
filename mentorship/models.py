from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Custom user with a role. One of the three ends of the program.

    MENTOR  - high school student offering lessons
    PARENT  - parent/student booking lessons
    TEACHER - elementary music teacher overseeing the program
    """

    class Role(models.TextChoices):
        MENTOR = "MENTOR", "High School Mentor"
        PARENT = "PARENT", "Parent / Student"
        TEACHER = "TEACHER", "Music Teacher"

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        blank=True,
        help_text="Chosen on first sign-in.",
    )

    @property
    def needs_onboarding(self) -> bool:
        return not self.role

    @property
    def display_name(self) -> str:
        return self.get_full_name() or self.username or self.email


class MentorProfile(models.Model):
    """Extra details for a high school mentor."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mentor_profile",
    )
    instruments = models.CharField(
        max_length=200,
        help_text="Comma-separated, e.g. 'Piano, Violin'.",
    )
    grade = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Mentor's grade level (9-12)."
    )
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.user.display_name} ({self.instruments})"

    @property
    def instrument_list(self) -> list[str]:
        return [s.strip() for s in self.instruments.split(",") if s.strip()]


class AvailabilitySlot(models.Model):
    """A specific time a mentor is available to teach. Bookable by a parent."""

    mentor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="slots",
        limit_choices_to={"role": User.Role.MENTOR},
    )
    start = models.DateTimeField()
    end = models.DateTimeField()
    location = models.CharField(
        max_length=200,
        default="Sherwood Forest Elementary - Music Room",
    )
    note = models.CharField(
        max_length=200, blank=True, help_text="Optional, e.g. 'Beginners welcome'."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start"]

    def __str__(self) -> str:
        return f"{self.mentor.display_name} @ {self.start:%a %b %d, %I:%M %p}"

    @property
    def is_booked(self) -> bool:
        return hasattr(self, "booking")

    @property
    def is_past(self) -> bool:
        return self.start < timezone.now()


class Booking(models.Model):
    """A parent books a slot for a named elementary student."""

    class Status(models.TextChoices):
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"

    slot = models.OneToOneField(
        AvailabilitySlot,
        on_delete=models.CASCADE,
        related_name="booking",
    )
    booked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    student_name = models.CharField(max_length=120)
    student_grade = models.CharField(
        max_length=20, blank=True, help_text="e.g. '3rd grade'."
    )
    goals = models.TextField(blank=True, help_text="What the student hopes to work on.")
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.student_name} with {self.slot.mentor.display_name}"


class LessonNote(models.Model):
    """Notes attached to a booking. Written by mentors or teachers, visible to teachers."""

    booking = models.ForeignKey(
        Booking, on_delete=models.CASCADE, related_name="notes"
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_notes"
    )
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Note on {self.booking} by {self.author.display_name}"


class Suggestion(models.Model):
    """A music teacher suggests an elementary student should take lessons."""

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="suggestions",
        limit_choices_to={"role": User.Role.TEACHER},
    )
    student_name = models.CharField(max_length=120)
    student_grade = models.CharField(max_length=20, blank=True)
    instrument = models.CharField(max_length=100, blank=True)
    reason = models.TextField(help_text="Why this student would benefit from lessons.")
    resolved = models.BooleanField(
        default=False, help_text="Mark when the student has been connected to a mentor."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["resolved", "-created_at"]

    def __str__(self) -> str:
        return f"Suggestion: {self.student_name} ({self.instrument})"
