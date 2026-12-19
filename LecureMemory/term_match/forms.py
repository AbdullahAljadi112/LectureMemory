from django import forms

from lectures.models import Lecture
from subjects.models import Subject


# Available PDF lectures

def get_available_lectures(user):

    return Lecture.objects.filter(
        user=user
    ).exclude(
        pdf_file=''
    ).exclude(
        pdf_file__isnull=True
    ).select_related(
        'subject'
    ).order_by(
        'title'
    )


# Subject selection

class SubjectSelectionForm(forms.Form):

    subject = forms.ModelChoiceField(

        queryset=Subject.objects.none(),

        label='Subject',

        empty_label='Select a subject',

        widget=forms.Select(attrs={
            'class': 'form-select'
        })

    )

    def __init__(self, *args, user=None, **kwargs):

        super().__init__(*args, **kwargs)

        if user and user.is_authenticated:

            lectures = get_available_lectures(user)

            self.fields['subject'].queryset = (
                Subject.objects.filter(
                    pk__in=lectures.values('subject_id')
                ).order_by('name')
            )


# Create Term Match game

class TermMatchCreateForm(forms.Form):

    TERM_COUNT_CHOICES = [

        (5, '5 Terms - Easy'),

        (10, '10 Terms - Medium'),

        (15, '15 Terms - Hard'),

    ]

    lecture = forms.ModelChoiceField(

        queryset=Lecture.objects.none(),

        label='Lecture',

        empty_label='Select a lecture',

        widget=forms.Select(attrs={
            'class': 'form-select'
        })

    )

    term_count = forms.TypedChoiceField(

        choices=TERM_COUNT_CHOICES,

        coerce=int,

        initial=5,

        label='Number of Terms',

        widget=forms.Select(attrs={
            'class': 'form-select'
        })

    )

    def __init__(
        self,
        *args,
        user=None,
        subject=None,
        **kwargs
    ):

        super().__init__(*args, **kwargs)

        if user and user.is_authenticated and subject:

            self.fields['lecture'].queryset = (
                get_available_lectures(user).filter(
                    subject=subject
                )
            )


# Submit a matching answer

class TermMatchMoveForm(forms.Form):

    term_id = forms.IntegerField(
        min_value=1
    )

    definition_id = forms.RegexField(

        regex=r'^[a-f0-9]{32}\Z',

        max_length=32

    )