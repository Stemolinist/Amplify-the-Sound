from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("onboarding/", views.onboarding, name="onboarding"),
    # Mentor
    path("mentor/", views.mentor_dashboard, name="mentor_dashboard"),
    path("mentor/profile/", views.mentor_profile, name="mentor_profile"),
    path("mentor/slots/new/", views.slot_create, name="slot_create"),
    path("mentor/slots/<int:pk>/delete/", views.slot_delete, name="slot_delete"),
    # Parent / student
    path("browse/", views.browse, name="browse"),
    path("book/<int:pk>/", views.book_slot, name="book_slot"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/cancel/", views.cancel_booking, name="cancel_booking"),
    # Teacher
    path("teacher/", views.teacher_dashboard, name="teacher_dashboard"),
    path("teacher/suggestions/new/", views.suggestion_create, name="suggestion_create"),
    path(
        "teacher/suggestions/<int:pk>/toggle/",
        views.suggestion_toggle,
        name="suggestion_toggle",
    ),
    # Shared
    path("bookings/<int:booking_pk>/notes/add/", views.add_note, name="add_note"),
    # Dev login (DEBUG only)
    path("dev-login/<str:role>/", views.dev_login, name="dev_login"),
]
