
from django.urls import path
from . import views

app_name = 'lectures'

urlpatterns = [
    path('', views.lecture_list, name='lecture_list'),
    path('create/', views.create_lecture, name='create_lecture'),
    path('<int:pk>/', views.lecture_detail, name='lecture_detail'),
    path('<int:pk>/edit/', views.edit_lecture, name='edit_lecture'),
    path('<int:pk>/delete/', views.delete_lecture, name='delete_lecture'),
]
