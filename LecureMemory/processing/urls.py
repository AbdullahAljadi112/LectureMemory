from django.urls import path
from . import views

app_name = 'processing'

urlpatterns = [

    path(
        '',
        views.processing_list,
        name='processing_list'
    ),

    path(
        'start/<int:lecture_id>/',
        views.start_processing,
        name='start_processing'
    ),

    path(
        '<int:pk>/',
        views.processing_detail,
        name='processing_detail'
    ),

    path(
        '<int:pk>/status/',
        views.processing_status,
        name='processing_status'
    ),

    path(
        '<int:pk>/delete/',
        views.processing_delete,
        name='processing_delete'
    ),

    path(
        '<int:pk>/download/',
        views.download_enhanced_pdf,
        name='download_enhanced_pdf'
    ),

]