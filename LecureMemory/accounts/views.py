from .models import Profile
from .forms import AvatarForm
from django.shortcuts import render, redirect
from django.contrib.auth import (
    login,
    logout,
    authenticate,
    update_session_auth_hash
)
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import (
    RegisterForm,
    EditProfileForm,
    ChangePasswordForm
)


def register_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Account created successfully.'
            )

            return redirect('accounts:profile')

    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


def login_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:profile')

    error = None

    if request.method == 'POST':

        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        remember_me = request.POST.get('remember_me') == 'on'

        if not identifier or not password:

            error = 'Please enter your username or email and password.'

        else:

            username = identifier

            # Search by username first
            account = User.objects.filter(
                username=identifier
            ).first()

            # Search by email if username was not found
            if account is None:

                matches = list(
                    User.objects.filter(
                        email__iexact=identifier
                    )[:2]
                )

                if len(matches) == 1:
                    username = matches[0].username

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                login(request, user)

                if remember_me:
                    request.session.set_expiry(60 * 60 * 24 * 30)
                else:
                    request.session.set_expiry(0)

                messages.success(
                    request,
                    'Login successful.'
                )

                return redirect('accounts:profile')

            else:
                error = 'Invalid username, email or password.'

    return render(request, 'accounts/login.html', {
        'error': error
    })


@login_required
@require_POST
def logout_view(request):

    logout(request)

    messages.success(
        request,
        'You have logged out successfully.'
    )

    return redirect('accounts:login')

@login_required
def profile_view(request):

    user = request.user

    profile, created = Profile.objects.get_or_create(
        user=user
    )

    total_lectures = user.lectures.count()

    completed_lectures = user.lectures.filter(
        status='completed'
    ).count()

    completion_rate = (
        round(completed_lectures / total_lectures * 100)
        if total_lectures else 0
    )

    context = {
        'profile': profile,
        'avatar_form': AvatarForm(),
        'total_subjects': user.subjects.count(),
        'total_lectures': total_lectures,
        'completed_lectures': completed_lectures,
        'total_quizzes': user.quizzes.count(),
        'completed_quizzes': user.quizzes.filter(
            status='completed'
        ).count(),
        'completion_rate': completion_rate,
        'recent_lectures': user.lectures.order_by(
            '-created_at'
        )[:4],
    }

    return render(
        request,
        'accounts/profile.html',
        context
    )

@login_required
def edit_profile_view(request):

    if request.method == 'POST':

        form = EditProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Profile updated successfully.'
            )

            return redirect('accounts:profile')

    else:

        form = EditProfileForm(
            instance=request.user
        )

    return render(request, 'accounts/edit_profile.html', {
        'form': form
    })


@login_required
def change_password_view(request):

    if request.method == 'POST':

        form = ChangePasswordForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():

            user = form.save()

            update_session_auth_hash(request, user)

            messages.success(
                request,
                'Password changed successfully.'
            )

            return redirect('accounts:profile')

    else:

        form = ChangePasswordForm(
            user=request.user
        )

    return render(request, 'accounts/change_password.html', {
        'form': form
    })
@login_required
@require_POST
def upload_avatar_view(request):

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    form = AvatarForm(
        request.POST,
        request.FILES
    )

    if form.is_valid() and request.FILES.get('avatar'):

        old_avatar = profile.avatar.name

        profile.avatar = form.cleaned_data['avatar']
        profile.save(update_fields=['avatar'])

        if old_avatar and old_avatar != profile.avatar.name:
            profile.avatar.storage.delete(old_avatar)

        messages.success(
            request,
            'Profile picture updated successfully.'
        )

    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)

        if not request.FILES.get('avatar'):
            messages.error(request, 'Please select an image.')

    return redirect('accounts:profile')


@login_required
@require_POST
def remove_avatar_view(request):

    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if profile.avatar:
        profile.avatar.delete(save=True)

        messages.success(
            request,
            'Profile picture removed successfully.'
        )

    return redirect('accounts:profile')
