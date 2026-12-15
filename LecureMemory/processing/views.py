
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
from django.db.models import Q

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


# ==========================================
# Processing List
# ==========================================

@login_required
def processing_list(request):

    jobs = ProcessingJob.objects.filter(
        lecture__user=request.user
    ).select_related(
        'lecture',
        'lecture__subject'
    ).order_by('-created_at', '-pk')

    return render(
        request,
        'processing/processing_list.html',
        {'jobs': jobs}
    )


# ==========================================
# Start Processing
# ==========================================

@login_required
@require_POST
def start_processing(request, lecture_id):

    lecture = get_object_or_404(
        Lecture,
        id=lecture_id,
        user=request.user
    )

    # Check available files
    has_pdf = bool(lecture.pdf_file)
    has_video = bool(lecture.video_file)

    # Require at least one file
    if not has_pdf and not has_video:

        messages.error(
            request,
            'Please upload at least one PDF or video file.'
        )

        return redirect(
            'lectures:lecture_detail',
            pk=lecture.pk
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

        # Stage 1: Extract PDF text if available
        if has_pdf:

            job.extracted_text = extract_pdf_text(
                lecture.pdf_file.path
            )

        else:

            job.extracted_text = ''

        job.progress = 25
        job.status = (
            'transcribing' if has_video else 'analyzing'
        )
        job.save()

        # Stage 2: Transcribe video if available
        if has_video:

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

        else:

            job.transcript = ''

        job.progress = 50
        job.status = 'analyzing'
        job.save()

        # Ensure there is content to analyze
        stage = 'Content validation'

        if not job.extracted_text.strip() and not job.transcript.strip():

            raise ValueError(
                'No readable lecture content was found.'
            )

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

        original_pdf_path = (
            lecture.pdf_file.path if has_pdf else None
        )

        pdf_data = generate_enhanced_pdf(
            original_pdf_path,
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


# ==========================================
# Processing Details + Navigation
# ==========================================

@login_required
def processing_detail(request, pk):

    jobs = ProcessingJob.objects.filter(
        lecture__user=request.user
    ).select_related(
        'lecture',
        'lecture__subject'
    )

    job = get_object_or_404(
        jobs,
        pk=pk
    )

    # Previous job in the processing list
    previous_job = jobs.filter(
        Q(created_at__gt=job.created_at) |
        Q(created_at=job.created_at, pk__gt=job.pk)
    ).order_by(
        'created_at',
        'pk'
    ).first()

    # Next job in the processing list
    next_job = jobs.filter(
        Q(created_at__lt=job.created_at) |
        Q(created_at=job.created_at, pk__lt=job.pk)
    ).order_by(
        '-created_at',
        '-pk'
    ).first()

    return render(
        request,
        'processing/processing_detail.html',
        {
            'job': job,
            'previous_job': previous_job,
            'next_job': next_job,
        }
    )


# ==========================================
# Delete Processing Job
# ==========================================

@login_required
@require_POST
def processing_delete(request, pk):

    with transaction.atomic():

        job = get_object_or_404(
            ProcessingJob.objects.select_for_update(),
            pk=pk,
            lecture__user=request.user
        )

        # Prevent deleting an active processing job
        if job.status not in [
            'pending',
            'completed',
            'failed'
        ]:

            messages.warning(
                request,
                'Cannot delete a job while processing.'
            )

            return redirect(
                'processing:processing_list'
            )

        lecture = job.lecture

        # Keep the generated file information
        storage = job.enhanced_pdf.storage
        file_name = job.enhanced_pdf.name

        # Delete the processing record
        job.delete()

        # Reset lecture status
        lecture.status = 'pending'
        lecture.save(
            update_fields=['status', 'updated_at']
        )

        # Delete generated PDF after database commit
        if file_name:

            def delete_generated_file():
                try:
                    storage.delete(file_name)
                except Exception:
                    logger.exception(
                        "Could not delete enhanced PDF: %s",
                        file_name
                    )

            transaction.on_commit(
                delete_generated_file
            )

    messages.success(
        request,
        'Processing job deleted successfully.'
    )

    return redirect(
        'processing:processing_list'
    )
