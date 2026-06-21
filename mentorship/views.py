from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    BookingForm,
    LessonNoteForm,
    MentorProfileForm,
    SlotForm,
    SuggestionForm,
)
from .models import AvailabilitySlot, Booking, MentorProfile, Suggestion, User


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def role_required(role):
    """Restrict a view to a single role. Redirects unauthenticated/role-less users."""

    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("account_login")
            if request.user.needs_onboarding:
                return redirect("onboarding")
            if request.user.role != role:
                return HttpResponseForbidden("This page is for a different role.")
            return view(request, *args, **kwargs)

        return wrapped

    return decorator


def _has_profile(user) -> bool:
    profile = getattr(user, "mentor_profile", None)
    return bool(profile and profile.instruments)


# ---------------------------------------------------------------------------
# Home / onboarding
# ---------------------------------------------------------------------------

def home(request):
    user = request.user
    if not user.is_authenticated:
        return render(request, "mentorship/landing.html")
    if user.needs_onboarding:
        return redirect("onboarding")
    return redirect(
        {
            User.Role.MENTOR: "mentor_dashboard",
            User.Role.PARENT: "browse",
            User.Role.TEACHER: "teacher_dashboard",
        }[user.role]
    )


@login_required
def onboarding(request):
    user = request.user
    if not user.needs_onboarding:
        return redirect("home")

    if request.method == "POST":
        role = request.POST.get("role")
        if role in User.Role.values:
            user.role = role
            user.save(update_fields=["role"])
            if role == User.Role.MENTOR:
                MentorProfile.objects.get_or_create(
                    user=user, defaults={"instruments": ""}
                )
                messages.success(request, "Welcome! Tell us what you teach.")
                return redirect("mentor_profile")
            messages.success(request, "You're all set.")
            return redirect("home")
        messages.error(request, "Please choose a role.")

    return render(request, "mentorship/onboarding.html", {"roles": User.Role.choices})


# ---------------------------------------------------------------------------
# Mentor (high school student)
# ---------------------------------------------------------------------------

@role_required(User.Role.MENTOR)
def mentor_dashboard(request):
    slots = (
        request.user.slots.select_related("booking", "booking__booked_by")
        .prefetch_related("booking__notes", "booking__notes__author")
        .order_by("start")
    )
    upcoming = [s for s in slots if not s.is_past]
    past = [s for s in slots if s.is_past]
    return render(
        request,
        "mentorship/mentor_dashboard.html",
        {
            "upcoming": upcoming,
            "past": past,
            "has_profile": _has_profile(request.user),
            "note_form": LessonNoteForm(),
        },
    )


@role_required(User.Role.MENTOR)
def mentor_profile(request):
    profile, _ = MentorProfile.objects.get_or_create(
        user=request.user, defaults={"instruments": ""}
    )
    if request.method == "POST":
        form = MentorProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile saved.")
            return redirect("mentor_dashboard")
    else:
        form = MentorProfileForm(instance=profile)
    return render(request, "mentorship/mentor_profile.html", {"form": form})


@role_required(User.Role.MENTOR)
def slot_create(request):
    if request.method == "POST":
        form = SlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.mentor = request.user
            slot.save()
            messages.success(request, "Availability added.")
            return redirect("mentor_dashboard")
    else:
        form = SlotForm()
    return render(request, "mentorship/slot_form.html", {"form": form})


@role_required(User.Role.MENTOR)
@require_POST
def slot_delete(request, pk):
    slot = get_object_or_404(AvailabilitySlot, pk=pk, mentor=request.user)
    if slot.is_booked:
        messages.error(request, "That slot is already booked — cancel the booking first.")
    else:
        slot.delete()
        messages.success(request, "Availability removed.")
    return redirect("mentor_dashboard")


# ---------------------------------------------------------------------------
# Parent / student
# ---------------------------------------------------------------------------

@role_required(User.Role.PARENT)
def browse(request):
    q = request.GET.get("q", "").strip()
    slots = (
        AvailabilitySlot.objects.filter(start__gte=timezone.now(), booking__isnull=True)
        .select_related("mentor", "mentor__mentor_profile")
        .order_by("start")
    )
    if q:
        slots = slots.filter(
            Q(mentor__mentor_profile__instruments__icontains=q)
            | Q(mentor__first_name__icontains=q)
            | Q(mentor__last_name__icontains=q)
        )
    return render(request, "mentorship/browse.html", {"slots": slots, "q": q})


@role_required(User.Role.PARENT)
def book_slot(request, pk):
    slot = get_object_or_404(
        AvailabilitySlot.objects.select_related("mentor", "mentor__mentor_profile"),
        pk=pk,
    )
    if slot.is_booked or slot.is_past:
        messages.error(request, "Sorry, that time is no longer available.")
        return redirect("browse")

    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.slot = slot
            booking.booked_by = request.user
            booking.save()
            messages.success(
                request,
                f"Booked! {slot.mentor.display_name} will see {booking.student_name}.",
            )
            return redirect("my_bookings")
    else:
        form = BookingForm()
    return render(request, "mentorship/book_slot.html", {"slot": slot, "form": form})


@role_required(User.Role.PARENT)
def my_bookings(request):
    bookings = (
        request.user.bookings.select_related("slot", "slot__mentor")
        .prefetch_related("notes", "notes__author")
        .order_by("-slot__start")
    )
    return render(request, "mentorship/my_bookings.html", {"bookings": bookings})


@role_required(User.Role.PARENT)
@require_POST
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, booked_by=request.user)
    slot = booking.slot
    booking.delete()  # frees the slot for others
    messages.success(request, f"Cancelled. {slot} is open again.")
    return redirect("my_bookings")


# ---------------------------------------------------------------------------
# Music teacher
# ---------------------------------------------------------------------------

@role_required(User.Role.TEACHER)
def teacher_dashboard(request):
    bookings = (
        Booking.objects.select_related("slot", "slot__mentor", "booked_by")
        .prefetch_related("notes", "notes__author")
        .order_by("-slot__start")
    )
    suggestions = Suggestion.objects.select_related("teacher").all()
    return render(
        request,
        "mentorship/teacher_dashboard.html",
        {"bookings": bookings, "suggestions": suggestions, "note_form": LessonNoteForm()},
    )


@role_required(User.Role.TEACHER)
def suggestion_create(request):
    if request.method == "POST":
        form = SuggestionForm(request.POST)
        if form.is_valid():
            suggestion = form.save(commit=False)
            suggestion.teacher = request.user
            suggestion.save()
            messages.success(request, "Suggestion added.")
            return redirect("teacher_dashboard")
    else:
        form = SuggestionForm()
    return render(request, "mentorship/suggestion_form.html", {"form": form})


@role_required(User.Role.TEACHER)
@require_POST
def suggestion_toggle(request, pk):
    suggestion = get_object_or_404(Suggestion, pk=pk)
    suggestion.resolved = not suggestion.resolved
    suggestion.save(update_fields=["resolved"])
    return redirect("teacher_dashboard")


# ---------------------------------------------------------------------------
# Lesson notes — mentors (on their own bookings) and teachers (on any)
# ---------------------------------------------------------------------------

@login_required
@require_POST
def add_note(request, booking_pk):
    booking = get_object_or_404(
        Booking.objects.select_related("slot", "slot__mentor"), pk=booking_pk
    )
    user = request.user
    is_mentor = user.role == User.Role.MENTOR and booking.slot.mentor_id == user.id
    is_teacher = user.role == User.Role.TEACHER
    if not (is_mentor or is_teacher):
        return HttpResponseForbidden("You can't add notes to this lesson.")

    form = LessonNoteForm(request.POST)
    if form.is_valid():
        note = form.save(commit=False)
        note.booking = booking
        note.author = user
        note.save()
        messages.success(request, "Note added.")
    else:
        messages.error(request, "Note can't be empty.")
    return redirect("mentor_dashboard" if is_mentor else "teacher_dashboard")


# ---------------------------------------------------------------------------
# Dev login (DEBUG only) — try the three roles without Google credentials
# ---------------------------------------------------------------------------

def dev_login(request, role):
    if not settings.DEBUG:
        return HttpResponseForbidden("Disabled.")
    role = role.upper()
    if role not in User.Role.values:
        return redirect("home")

    UserModel = get_user_model()
    username = f"demo_{role.lower()}"
    user, created = UserModel.objects.get_or_create(
        username=username,
        defaults={
            "email": f"{username}@example.com",
            "role": role,
            "first_name": "Demo",
            "last_name": role.title(),
        },
    )
    if created and role == User.Role.MENTOR:
        MentorProfile.objects.get_or_create(
            user=user, defaults={"instruments": "Piano, Guitar", "grade": 11}
        )
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return redirect("home")
