from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.home, name='home'),

    path(
        'theme/toggle/',
        views.toggle_theme,
        name='toggle_theme'
    ),

    path(
        'search/',
        views.search_lectures,
        name='search_lectures'
    ),
]