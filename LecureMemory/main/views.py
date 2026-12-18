from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.views.decorators.cache import never_cache
from django.core.paginator import Paginator

from lectures.views import visible_lectures
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme


def home(request):
    return render(request, 'main/home.html')


@require_POST
def toggle_theme(request):

    # Read current theme
    current_theme = request.COOKIES.get(
        'lecturememory_theme',
        'dark'
    )

    # Toggle theme
    new_theme = 'dark' if current_theme == 'light' else 'light'

    # Return to the current page
    next_url = request.POST.get('next', '/')

    # Prevent unsafe redirects
    if (
        not next_url.startswith('/')
        or next_url.startswith('//')
        or not url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure()
        )
    ):
        next_url = '/'

    response = redirect(next_url)

    # Save theme for one year
    response.set_cookie(
        key='lecturememory_theme',
        value=new_theme,
        max_age=60 * 60 * 24 * 365,
        path='/',
        httponly=True,
        secure=request.is_secure(),
        samesite='Lax'
    )

    return response
@login_required
@never_cache
def search_lectures(request):

    query = request.GET.get('q', '').strip()[:150]

    lectures = visible_lectures(request.user)

    if query:

        lectures = lectures.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(subject__name__icontains=query)
        ).order_by('-created_at')

    else:

        lectures = lectures.none()

    paginator = Paginator(lectures, 12)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    return render(
        request,
        'main/search_results.html',
        {
            'search_query': query,
            'page_obj': page_obj,
            'results_count': paginator.count,
        }
    )