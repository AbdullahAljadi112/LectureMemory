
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

        self.fields['pdf_file'].required = False
        self.fields['video_file'].required = False

        self.fields['pdf_file'].help_text = (
            'Optional if a video is uploaded.'
        )

        self.fields['video_file'].help_text = (
            'Optional if a PDF is uploaded.'
        )

    def clean(self):
        cleaned_data = super().clean()

        pdf_file = cleaned_data.get('pdf_file')
        video_file = cleaned_data.get('video_file')

        if not pdf_file and not video_file:
            raise forms.ValidationError(
                'Please upload at least one file: a PDF or a video.'
            )

        return cleaned_data
