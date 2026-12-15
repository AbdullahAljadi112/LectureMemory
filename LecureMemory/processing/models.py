
from django.db import models
from django.utils import timezone


class ProcessingJob(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('extracting', 'Extracting PDF'),
        ('transcribing', 'Transcribing Video'),
        ('analyzing', 'Analyzing Content'),
        ('generating', 'Generating PDF'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    lecture = models.OneToOneField(
        'lectures.Lecture',
        on_delete=models.CASCADE,
        related_name='processing_job'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    progress = models.PositiveSmallIntegerField(default=0)

    extracted_text = models.TextField(blank=True)

    transcript = models.TextField(blank=True)

    analysis_result = models.JSONField(
        default=dict,
        blank=True
    )

    enhanced_pdf = models.FileField(
        upload_to='lectures/enhanced/',
        blank=True,
        null=True
    )

    error_message = models.TextField(blank=True)

    started_at = models.DateTimeField(
        blank=True,
        null=True
    )

    completed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Processing: {self.lecture.title}"

    def mark_started(self):
        self.status = 'extracting'
        self.progress = 5
        self.started_at = timezone.now()
        self.save()

    def mark_completed(self):
        self.status = 'completed'
        self.progress = 100
        self.completed_at = timezone.now()
        self.save()

    def mark_failed(self, error):
        self.status = 'failed'
        self.error_message = str(error)
        self.save()
