
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from lectures.models import Lecture
from .models import ProcessingJob


@login_required
def processing_list(request):

    jobs = ProcessingJob.objects.filter(
        lecture__user=request.user
    ).select_related(
        'lecture',
        'lecture__subject'
    ).order_by('-created_at')

    return render(
        request,
        'processing/processing_list.html',
        {'jobs': jobs}
    )


@login_required
def start_processing(request, lecture_id):

    if request.method != 'POST':
        messages.error(request, 'Invalid request.')
        return redirect('lectures:lecture_list')

    lecture = get_object_or_404(
        Lecture,
        id=lecture_id,
        user=request.user
    )

    job, created = ProcessingJob.objects.get_or_create(
        lecture=lecture
    )

    if created:
        lecture.status = 'processing'
        lecture.save(update_fields=['status', 'updated_at'])

        messages.success(
            request,
            'Processing job created successfully.'
        )
    else:
        messages.info(
            request,
            'A processing job already exists for this lecture.'
        )

    return redirect(
        'processing:processing_detail',
        pk=job.pk
    )


@login_required
def processing_detail(request, pk):

    job = get_object_or_404(
        ProcessingJob.objects.select_related('lecture'),
        pk=pk,
        lecture__user=request.user
    )

    return render(
        request,
        'processing/processing_detail.html',
        {'job': job}
    )
