
from django.urls import path
from . import views

app_name = 'lectures'

urlpatterns = [
    path('', views.lecture_list, name='lecture_list'),
    path('create/', views.create_lecture, name='create_lecture'),
]

