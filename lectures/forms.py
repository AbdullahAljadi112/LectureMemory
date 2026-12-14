
from django import forms
from .models import Lecture
from subjects.models import Subject


class LectureForm(forms.ModelForm):

    class Meta:
        model = Lecture
        fields = [
            'subject',
            'title',
            'description',
            'pdf_file',
            'video_file',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter lecture title'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter lecture description',
                'rows': 4
            }),

            'subject': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['subject'].queryset = Subject.objects.filter(
                user=user
            )
        else:
            self.fields['subject'].queryset = Subject.objects.none()
