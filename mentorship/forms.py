from django import forms
from django.utils import timezone

from .models import AvailabilitySlot, Booking, LessonNote, MentorProfile, Suggestion

_TEXT = "w-full rounded-lg border border-slate-300 px-3 py-2 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-200 outline-none"


def _style(fields):
    """Apply consistent Tailwind classes to a form's widgets."""
    for field in fields.values():
        widget = field.widget
        base = "h-28 " + _TEXT if isinstance(widget, forms.Textarea) else _TEXT
        css = widget.attrs.get("class", "")
        widget.attrs["class"] = (css + " " + base).strip()


class MentorProfileForm(forms.ModelForm):
    class Meta:
        model = MentorProfile
        fields = ["instruments", "grade", "bio"]
        widgets = {
            "instruments": forms.TextInput(attrs={"placeholder": "Piano, Violin"}),
            "bio": forms.Textarea(attrs={"placeholder": "A little about your music background and teaching style."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class SlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ["start", "end", "location", "note"]
        widgets = {
            "start": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "end": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
            "note": forms.TextInput(attrs={"placeholder": "Beginners welcome"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["start"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["end"].input_formats = ["%Y-%m-%dT%H:%M"]
        _style(self.fields)

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("start"), cleaned.get("end")
        if start and end and end <= start:
            self.add_error("end", "End time must be after the start time.")
        if start and start < timezone.now():
            self.add_error("start", "Pick a time in the future.")
        return cleaned


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["student_name", "student_grade", "goals"]
        widgets = {
            "student_name": forms.TextInput(attrs={"placeholder": "Alex Rivera"}),
            "student_grade": forms.TextInput(attrs={"placeholder": "3rd grade"}),
            "goals": forms.Textarea(attrs={"placeholder": "Wants to learn to read sheet music."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)


class LessonNoteForm(forms.ModelForm):
    class Meta:
        model = LessonNote
        fields = ["body"]
        widgets = {"body": forms.Textarea(attrs={"placeholder": "How did the lesson go? What to work on next?"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["body"].label = "Lesson note"
        _style(self.fields)


class SuggestionForm(forms.ModelForm):
    class Meta:
        model = Suggestion
        fields = ["student_name", "student_grade", "instrument", "reason"]
        widgets = {
            "student_name": forms.TextInput(attrs={"placeholder": "Jordan Lee"}),
            "student_grade": forms.TextInput(attrs={"placeholder": "4th grade"}),
            "instrument": forms.TextInput(attrs={"placeholder": "Cello"}),
            "reason": forms.Textarea(attrs={"placeholder": "Shows strong rhythm in class and is eager to learn."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self.fields)
