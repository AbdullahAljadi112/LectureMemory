
import logging

from django.utils import timezone
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .forms import QuizCreateForm
from .models import Quiz, QuizQuestion
from .ai_services import generate_quiz


logger = logging.getLogger(__name__)


# ==========================================
# 1. Quiz List
# ==========================================

@login_required
def quiz_list(request):

    quizzes = Quiz.objects.filter(
        user=request.user
    ).select_related(
        "lecture"
    ).order_by("-created_at")

    return render(
        request,
        "quizzes/quiz_list.html",
        {
            "quizzes": quizzes
        }
    )


# ==========================================
# 2. Create AI Quiz
# ==========================================

@login_required
def quiz_create(request):

    if request.method == "POST":

        form = QuizCreateForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():

            lecture = form.cleaned_data["lecture"]

            question_count = int(
                form.cleaned_data["question_count"]
            )

            # Check PDF availability
            if not lecture.pdf_file:

                messages.error(
                    request,
                    "This lecture does not have a PDF file."
                )

                return redirect("quizzes:quiz_create")

            if not lecture.pdf_file.storage.exists(
                lecture.pdf_file.name
            ):

                messages.error(
                    request,
                    "The lecture PDF is not available. "
                    "Please upload it again."
                )

                return redirect("quizzes:quiz_create")

            # Create quiz record
            quiz = Quiz.objects.create(
                user=request.user,
                lecture=lecture,
                title=f"{lecture.title} - AI Quiz",
                question_count=question_count,
                status="generating"
            )

            try:

                # Generate questions using Gemini
                questions = generate_quiz(
                    lecture.pdf_file.path,
                    question_count
                )

                # Save generated questions
                with transaction.atomic():

                    for index, question in enumerate(
                        questions,
                        start=1
                    ):

                        QuizQuestion.objects.create(
                            quiz=quiz,
                            order=index,
                            question=question["question"],
                            options=question["options"],
                            correct_answer=question["correct_answer"],
                            explanation=question.get(
                                "explanation", ""
                            )
                        )

                    quiz.status = "ready"

                    quiz.save(
                        update_fields=["status"]
                    )

                messages.success(
                    request,
                    "Your AI Quiz has been generated successfully!"
                )

                return redirect(
                    "quizzes:quiz_detail",
                    pk=quiz.pk
                )

            except Exception:

                logger.exception(
                    "AI Quiz generation failed for quiz %s",
                    quiz.pk
                )

                quiz.status = "failed"

                quiz.error_message = (
                    "Quiz generation failed. Please try again."
                )

                quiz.save(
                    update_fields=[
                        "status",
                        "error_message"
                    ]
                )

                messages.error(
                    request,
                    "Could not generate the quiz. Please try again."
                )

                return redirect("quizzes:quiz_list")

    else:

        form = QuizCreateForm(
            user=request.user
        )

    return render(
        request,
        "quizzes/quiz_create.html",
        {
            "form": form
        }
    )


# ==========================================
# 3. Quiz Details, Submission and Results
# ==========================================

@login_required
def quiz_detail(request, pk):

    quiz = get_object_or_404(
        Quiz.objects.prefetch_related("questions"),
        pk=pk,
        user=request.user
    )

    questions = list(
        quiz.questions.all()
    )

    total_questions = len(questions)

    # ======================================
    # Submit Quiz
    # ======================================

    if request.method == "POST":

        if quiz.status != "ready":

            messages.warning(
                request,
                "This quiz has already been submitted or is unavailable."
            )

            return redirect(
                "quizzes:quiz_detail",
                pk=quiz.pk
            )

        submitted_answers = {}

        has_missing_answers = False
        has_invalid_answers = False

        for question in questions:

            selected = request.POST.get(
                f"question_{question.pk}",
                ""
            )

            valid_options = {
                option["key"]
                for option in question.options
            }

            if not selected:

                has_missing_answers = True

            elif selected not in valid_options:

                has_invalid_answers = True

            submitted_answers[str(question.pk)] = selected

        # Validate all answers
        if has_missing_answers or has_invalid_answers:

            if has_missing_answers:

                messages.error(
                    request,
                    "Please answer all questions before submitting."
                )

            if has_invalid_answers:

                messages.error(
                    request,
                    "One or more selected answers are invalid."
                )

            # Restore previously selected answers
            for question in questions:

                question.selected_answer = (
                    submitted_answers.get(
                        str(question.pk),
                        ""
                    )
                )

            return render(
                request,
                "quizzes/quiz_detail.html",
                {
                    "quiz": quiz,
                    "questions": questions,
                    "total_questions": total_questions,
                }
            )

        # Calculate correct answers
        correct_count = sum(
            1
            for question in questions
            if submitted_answers[str(question.pk)]
            == question.correct_answer
        )

        incorrect_count = (
            total_questions - correct_count
        )

        percentage = (
            round(
                (correct_count / total_questions) * 100
            )
            if total_questions else 0
        )

        # Save results
        with transaction.atomic():

            quiz.answers = submitted_answers

            quiz.score = correct_count

            quiz.status = "completed"

            quiz.completed_at = timezone.now()

            quiz.save(
                update_fields=[
                    "answers",
                    "score",
                    "status",
                    "completed_at",
                ]
            )

        messages.success(
            request,
            "Quiz submitted successfully!"
        )

        return redirect(
            "quizzes:quiz_detail",
            pk=quiz.pk
        )

    # ======================================
    # Prepare Quiz Results
    # ======================================

    question_results = []

    if quiz.status == "completed":

        for question in questions:

            selected_answer = quiz.answers.get(
                str(question.pk),
                ""
            )

            selected_option = next(
                (
                    option["text"]
                    for option in question.options
                    if option["key"] == selected_answer
                ),
                "No answer"
            )

            correct_option = next(
                (
                    option["text"]
                    for option in question.options
                    if option["key"] == question.correct_answer
                ),
                "Unavailable"
            )

            # Attach result information
            question.is_correct = (
                selected_answer == question.correct_answer
            )

            question.selected_answer = selected_answer

            question.selected_option_text = (
                selected_option
            )
            question_results.append(question)

    # ======================================
    # Final Statistics
    # ======================================

    if quiz.status == "completed":

        correct_count = quiz.score

        incorrect_count = (
            total_questions - correct_count
        )

        percentage = (
            round(
                (correct_count / total_questions) * 100
            )
            if total_questions else 0
        )

    else:

        correct_count = 0
        incorrect_count = 0
        percentage = 0

    # ======================================
    # Render Page
    # ======================================

    return render(
        request,
        "quizzes/quiz_detail.html",
        {
            "quiz": quiz,

            "questions": (
                question_results
                if quiz.status == "completed"
                else questions
            ),

            "total_questions": total_questions,

            "correct_count": correct_count,

            "incorrect_count": incorrect_count,

            "percentage": percentage,
        }
    )
