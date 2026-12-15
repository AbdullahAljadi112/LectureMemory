import logging
import tempfile
from pathlib import Path

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.base import ContentFile
from django.views.decorators.http import require_POST
from django.db import transaction

from lectures.models import Lecture
from .models import ProcessingJob

from .ai_services import (
    extract_pdf_text,
    extract_audio,
    transcribe_audio,
    analyze_lecture,
    generate_enhanced_pdf,
)


logger = logging.getLogger(__name__)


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
@require_POST
def start_processing(request, lecture_id):

    lecture = get_object_or_404(
        Lecture,
        id=lecture_id,
        user=request.user
    )

    job, created = ProcessingJob.objects.get_or_create(
        lecture=lecture
    )

    # Prevent duplicate processing
    with transaction.atomic():

        updated = ProcessingJob.objects.filter(
            pk=job.pk,
            status__in=['pending', 'failed']
        ).update(
            status='extracting',
            progress=5,
            error_message=''
        )

        if not updated:

            messages.info(
                request,
                'A processing job already exists.'
            )

            return redirect(
                'processing:processing_detail',
                pk=job.pk
            )

        job.refresh_from_db()

        lecture.status = 'processing'
        lecture.save(
            update_fields=['status', 'updated_at']
        )

        job.completed_at = None
        job.extracted_text = ''
        job.transcript = ''
        job.analysis_result = {}
        job.mark_started()

    stage = 'PDF extraction'

    try:

        # Stage 1: Extract PDF text
        job.extracted_text = extract_pdf_text(
            lecture.pdf_file.path
        )

        job.progress = 25
        job.status = 'transcribing'
        job.save()

        # Stage 2: Extract and transcribe audio
        stage = 'Video transcription'

        with tempfile.TemporaryDirectory() as temp_dir:

            audio_path = Path(temp_dir) / "lecture.mp3"

            extract_audio(
                lecture.video_file.path,
                audio_path
            )

            job.transcript = transcribe_audio(
                audio_path
            )

        job.progress = 50
        job.status = 'analyzing'
        job.save()

        # Stage 3: AI analysis
        stage = 'AI analysis'

        analysis = analyze_lecture(
            job.extracted_text,
            job.transcript
        )

        job.analysis_result = {
            'content': analysis
        }

        job.progress = 75
        job.status = 'generating'
        job.save()

        # Stage 4: Generate enhanced PDF
        stage = 'Enhanced PDF generation'

        pdf_data = generate_enhanced_pdf(
            lecture.pdf_file.path,
            analysis
        )

        job.enhanced_pdf.save(
            f"lecture_{lecture.pk}_enhanced.pdf",
            ContentFile(pdf_data),
            save=False
        )

        job.mark_completed()

        lecture.status = 'completed'
        lecture.save(
            update_fields=['status', 'updated_at']
        )

        messages.success(
            request,
            'Lecture processed successfully!'
        )

    except Exception:

        logger.exception(
            "Processing failed for job %s at %s",
            job.pk,
            stage
        )

        job.mark_failed(
            f"Processing failed during: {stage}."
        )

        lecture.status = 'failed'
        lecture.save(
            update_fields=['status', 'updated_at']
        )

        messages.error(
            request,
            'Processing failed. Please try again.'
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