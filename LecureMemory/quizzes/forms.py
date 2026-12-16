
from django import forms
from lectures.models import Lecture


class QuizCreateForm(forms.Form):

    lecture = forms.ModelChoiceField(
        queryset=Lecture.objects.none(),
        label="Choose Lecture",
        empty_label="Select a lecture"
    )

    question_count = forms.ChoiceField(
        choices=[
            (10, "10 Questions"),
            (15, "15 Questions"),
            (20, "20 Questions"),
        ],
        initial=10,
        label="Number of Questions"
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user:
            self.fields["lecture"].queryset = (
                Lecture.objects.filter(
                    user=user
                ).order_by("-created_at")
            )
