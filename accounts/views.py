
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

    context = {
        'total_subjects': user.subjects.count(),
        'total_lectures': user.lectures.count(),
        'completed_lectures': user.lectures.filter(
            status='completed'
        ).count(),
    }

    return render(request, 'accounts/profile.html', context)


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
