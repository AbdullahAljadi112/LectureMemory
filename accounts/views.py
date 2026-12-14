
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import RegisterForm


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

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:

            error = 'Please enter your username and password.'

        else:

            user = authenticate(
                request,
                username=username,
                password=password
            )

            if user is not None:

                login(request, user)

                messages.success(
                    request,
                    'Login successful.'
                )

                return redirect('accounts:profile')

            else:
                error = 'Invalid username or password.'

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

    return render(request, 'accounts/profile.html')
