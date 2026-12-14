
from django.urls import path
from . import views

app_name = 'subjects'

urlpatterns = [
    # List all subjects
    path('', views.subject_list, name='subject_list'),

    # Create a new subject
    path('create/', views.subject_create, name='subject_create'),

    # Update an existing subject
    path('<int:pk>/update/', views.subject_update, name='subject_update'),

    # Delete an existing subject
    path('<int:pk>/delete/', views.subject_delete, name='subject_delete'),
]
