from django.db import models
from django.conf import settings


class TermMatchGame(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='term_match_games'
    )

    lecture = models.ForeignKey(
        'lectures.Lecture',
        on_delete=models.CASCADE,
        related_name='term_match_games'
    )

    pairs = models.JSONField(default=list)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def term_count(self):
        return len(self.pairs)

    def __str__(self):
        return f'Term Match - {self.lecture.title}'


class TermMatchAttempt(models.Model):

    game = models.ForeignKey(
        TermMatchGame,
        on_delete=models.CASCADE,
        related_name='attempts'
    )

    matched_pair_ids = models.JSONField(default=list)

    total_moves = models.PositiveIntegerField(default=0)

    started_at = models.DateTimeField(auto_now_add=True)

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['-started_at']

    @property
    def correct_matches(self):
        return len(self.matched_pair_ids)

    @property
    def incorrect_matches(self):
        return max(
            0,
            self.total_moves - self.correct_matches
        )

    @property
    def accuracy(self):
        if self.total_moves == 0:
            return 0

        return round(
            self.correct_matches / self.total_moves * 100
        )

    @property
    def is_completed(self):
        return self.completed_at is not None

    def __str__(self):
        return f'Attempt #{self.pk} - {self.game}'