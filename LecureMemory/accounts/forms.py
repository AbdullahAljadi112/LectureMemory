from .models import Profile
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator


class RegisterForm(forms.Form):

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()
    username = forms.CharField(
        max_length=150,
        validators=[UnicodeUsernameValidator()]
    )
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput
    )
    confirm_password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput
    )

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'This username is already taken.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password:
            user = User(
                username=cleaned_data.get('username', ''),
                email=cleaned_data.get('email', ''),
                first_name=cleaned_data.get('first_name', ''),
                last_name=cleaned_data.get('last_name', '')
            )

            try:
                validate_password(password, user)
            except forms.ValidationError as error:
                self.add_error('password', error)

        if password and confirm_password:
            if password != confirm_password:
                self.add_error(
                    'confirm_password',
                    'Passwords do not match.'
                )

        return cleaned_data

    def save(self):
        return User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name']
        )


class EditProfileForm(forms.ModelForm):

    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta:
        model = User

        fields = [
            'first_name',
            'last_name',
            'username',
            'email'
        ]

    def clean_username(self):
        username = self.cleaned_data['username']

        if User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                'This username is already taken.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data['email']

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk).exists():

            raise forms.ValidationError(
                'This email is already registered.'
            )

        return email


class ChangePasswordForm(PasswordChangeForm):
    pass
class AvatarForm(forms.ModelForm):

    class Meta:
        model = Profile
        fields = ['avatar']

        widgets = {
            'avatar': forms.FileInput(attrs={
                'accept': 'image/jpeg,image/png,image/webp',
                'id': 'avatar-input'
            })
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')

        if avatar:
            if avatar.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    'Image size must not exceed 5 MB.'
                )

            if avatar.image.format not in ['JPEG', 'PNG', 'WEBP']:
                raise forms.ValidationError(
                    'Only JPG, PNG and WEBP images are allowed.'
                )

        return avatar