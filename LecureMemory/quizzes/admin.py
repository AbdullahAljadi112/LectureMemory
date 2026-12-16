
from django.contrib import admin
from .models import Quiz, QuizQuestion


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 0


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'user',
        'lecture',
        'question_count',
        'score',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')
    search_fields = ('title', 'user__username', 'lecture__title')
    inlines = [QuizQuestionInline]


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ('quiz', 'order', 'correct_answer')
    list_filter = ('quiz',)
