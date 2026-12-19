from django.urls import path
from . import views

app_name = 'term_match'

urlpatterns = [
    path('', views.term_match_list, name='term_match_list'),

    path('create/', views.term_match_create, name='term_match_create'),

    path('play/<int:attempt_id>/', views.term_match_game, name='term_match_game'),

    path('play/<int:attempt_id>/match/', views.term_match_move, name='term_match_move'),

    path('result/<int:attempt_id>/', views.term_match_result, name='term_match_result'),

    path('replay/<int:game_id>/', views.term_match_replay, name='term_match_replay'),
]