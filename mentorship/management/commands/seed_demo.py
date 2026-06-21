from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from mentorship.models import (
    AvailabilitySlot,
    Booking,
    LessonNote,
    MentorProfile,
    Suggestion,
    User,
)


class Command(BaseCommand):
    help = "Populate the database with demo mentors, parents, teachers, slots and bookings."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete existing demo data first.",
        )

    def handle(self, *args, **options):
        if options["reset"]:
            User.objects.filter(username__startswith="demo_").delete()
            self.stdout.write("Cleared old demo_* users.\n")

        def make_user(username, first, last, role):
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@example.com",
                    "first_name": first,
                    "last_name": last,
                    "role": role,
                },
            )
            return user

        # --- Mentors (high school students) -------------------------------
        maya = make_user("demo_maya", "Maya", "Chen", User.Role.MENTOR)
        MentorProfile.objects.get_or_create(
            user=maya,
            defaults={"instruments": "Piano, Voice", "grade": 11,
                      "bio": "Played piano for 9 years; loves teaching beginners."},
        )
        liam = make_user("demo_liam", "Liam", "Okafor", User.Role.MENTOR)
        MentorProfile.objects.get_or_create(
            user=liam,
            defaults={"instruments": "Violin, Viola", "grade": 12,
                      "bio": "Concertmaster of the Interlake orchestra."},
        )

        # --- Parent + teacher ---------------------------------------------
        parent = make_user("demo_parent", "Demo", "Parent", User.Role.PARENT)
        teacher = make_user("demo_teacher", "Ms.", "Rivera", User.Role.TEACHER)

        # --- Slots ---------------------------------------------------------
        now = timezone.now().replace(minute=0, second=0, microsecond=0)

        def slot(mentor, days_out, hour, note=""):
            start = (now + timedelta(days=days_out)).replace(hour=hour)
            obj, _ = AvailabilitySlot.objects.get_or_create(
                mentor=mentor, start=start,
                defaults={"end": start + timedelta(minutes=45), "note": note},
            )
            return obj

        s1 = slot(maya, 2, 15, "Beginners welcome")
        slot(maya, 4, 16)
        s3 = slot(liam, 3, 15, "Bring your own violin if you have one")
        slot(liam, 5, 16)

        # A past slot with notes, to show lesson history
        past_start = (now - timedelta(days=5)).replace(hour=15)
        past_slot, _ = AvailabilitySlot.objects.get_or_create(
            mentor=maya, start=past_start,
            defaults={"end": past_start + timedelta(minutes=45)},
        )

        # --- Bookings ------------------------------------------------------
        b1, _ = Booking.objects.get_or_create(
            slot=s1,
            defaults={"booked_by": parent, "student_name": "Alex Rivera",
                      "student_grade": "3rd grade", "goals": "Learn to read sheet music."},
        )
        Booking.objects.get_or_create(
            slot=s3,
            defaults={"booked_by": parent, "student_name": "Sam Park",
                      "student_grade": "4th grade", "goals": "Wants to try the violin."},
        )
        past_booking, _ = Booking.objects.get_or_create(
            slot=past_slot,
            defaults={"booked_by": parent, "student_name": "Alex Rivera",
                      "student_grade": "3rd grade"},
        )

        # --- Lesson notes --------------------------------------------------
        if not past_booking.notes.exists():
            LessonNote.objects.create(
                booking=past_booking, author=maya,
                body="Great first lesson! Alex learned the names of the white keys. "
                     "Practice finding middle C this week.",
            )
            LessonNote.objects.create(
                booking=past_booking, author=teacher,
                body="Thanks Maya — I'll reinforce note names in class.",
            )

        # --- Suggestions ---------------------------------------------------
        Suggestion.objects.get_or_create(
            teacher=teacher, student_name="Jordan Lee",
            defaults={"student_grade": "4th grade", "instrument": "Cello",
                      "reason": "Strong sense of rhythm and very eager in music class."},
        )
        Suggestion.objects.get_or_create(
            teacher=teacher, student_name="Priya Patel",
            defaults={"student_grade": "2nd grade", "instrument": "Piano",
                      "reason": "Hums melodies constantly — would thrive with lessons."},
        )

        self.stdout.write(self.style.SUCCESS(
            "Demo data ready. Log in via the quick-login buttons on the home page."
        ))
