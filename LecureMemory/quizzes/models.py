
from django.conf import settings
from django.db import models


class Quiz(models.Model):

    STATUS_CHOICES = [
        ('generating', 'Generating'),
        ('ready', 'Ready'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    QUESTION_COUNT_CHOICES = [
        (10, '10 Questions'),
        (15, '15 Questions'),
        (20, '20 Questions'),
    ]

    # Quiz Owner
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='quizzes'
    )

    # Related Lecture
    lecture = models.ForeignKey(
        'lectures.Lecture',
        on_delete=models.CASCADE,
        related_name='quizzes'
    )

    # Quiz Information
    title = models.CharField(
        max_length=255,
        default='AI Generated Quiz'
    )

    question_count = models.PositiveSmallIntegerField(
        choices=QUESTION_COUNT_CHOICES,
        default=10
    )

    # Quiz Status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='generating'
    )

    # Quiz Results
    score = models.PositiveSmallIntegerField(
        default=0
    )

    answers = models.JSONField(
        default=dict,
        blank=True
    )

    error_message = models.TextField(
        blank=True
    )

    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.title} - {self.user}"

    @property
    def total_questions(self):
        return self.questions.count()

    @property
    def incorrect_count(self):
        return max(
            0,
            self.total_questions - self.score
        )

    @property
    def percentage(self):
        total = self.total_questions

        if total == 0:
            return 0

        return round(
            (self.score / total) * 100
        )


class QuizQuestion(models.Model):

    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    # Related Quiz
    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name='questions'
    )

    # Question Information
    order = models.PositiveSmallIntegerField()

    question = models.TextField()

    options = models.JSONField(
        default=list
    )

    correct_answer = models.CharField(
        max_length=1,
        choices=OPTION_CHOICES
    )

    explanation = models.TextField(
        blank=True
    )

    # Get the correct answer text
    @property
    def correct_option_text(self):

        for option in self.options:

            if option.get('key') == self.correct_answer:
                return option.get('text', 'Unavailable')

        return 'Unavailable'

    class Meta:

        ordering = ['order']

        constraints = [
            models.UniqueConstraint(
                fields=['quiz', 'order'],
                name='unique_quiz_question_order'
            )
        ]

    def __str__(self):
        return f"Question {self.order} - {self.quiz.title}"
