
from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator


class Lecture(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='lectures'
    )

    subject = models.ForeignKey(
        'subjects.Subject',
        on_delete=models.CASCADE,
        related_name='lectures'
    )

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    pdf_file = models.FileField(
        upload_to='lectures/pdfs/',
        blank=True,
        validators=[
            FileExtensionValidator(['pdf'])
        ]
    )

    video_file = models.FileField(
        upload_to='lectures/videos/',
        blank=True,
        validators=[
            FileExtensionValidator(['mp4', 'mov', 'mkv'])
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
