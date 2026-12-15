
from django.contrib import admin
from .models import ProcessingJob


@admin.register(ProcessingJob)
class ProcessingJobAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'lecture',
        'status',
        'progress',
        'created_at',
    )

    list_filter = (
        'status',
        'created_at',
    )

    search_fields = (
        'lecture__title',
        'lecture__user__username',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
        'started_at',
        'completed_at',
    )
