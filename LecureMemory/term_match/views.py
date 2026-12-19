import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from .models import TermMatchGame, TermMatchAttempt
from .forms import (
    SubjectSelectionForm,
    TermMatchCreateForm,
    TermMatchMoveForm,
)
from .services import generate_terms


logger = logging.getLogger(__name__)


# Permission helpers

def user_games(user):
    return TermMatchGame.objects.filter(
        user=user,
        lecture__user=user
    ).select_related('lecture', 'lecture__subject')


def get_attempt(user, attempt_id):
    return get_object_or_404(
        TermMatchAttempt.objects.select_related(
            'game', 'game__lecture', 'game__lecture__subject'
        ),
        pk=attempt_id,
        game__user=user,
        game__lecture__user=user
    )


def remaining_pairs(attempt):
    matched = set(attempt.matched_pair_ids)
    return [
        pair for pair in attempt.game.pairs
        if pair['id'] not in matched
    ]


# Challenge history

@login_required
@never_cache
def term_match_list(request):
    games = user_games(request.user).prefetch_related('attempts')

    for game in games:
        attempts = list(game.attempts.all())
        game.latest_attempt = attempts[0] if attempts else None

    return render(request, 'term_match/term_match_list.html', {
        'games': games
    })


# Create challenge

@login_required
@never_cache
def term_match_create(request):
    is_post = request.method == 'POST'
    data = request.POST if is_post else request.GET

    subject_form = SubjectSelectionForm(
        data or None, user=request.user
    )

    subject = None
    form = None

    if subject_form.is_valid():
        subject = subject_form.cleaned_data['subject']

        form = TermMatchCreateForm(
            request.POST if is_post else None,
            user=request.user,
            subject=subject
        )

        if is_post and form.is_valid():
            lecture = form.cleaned_data['lecture']
            count = form.cleaned_data['term_count']

            try:
                pairs = generate_terms(lecture, count)

            except Exception:
                logger.exception('Term generation failed: %s', lecture.pk)

                form.add_error(
                    None,
                    'Unable to generate terms. Check your PDF or try fewer terms.'
                )

            else:
                with transaction.atomic():
                    game = TermMatchGame.objects.create(
                        user=request.user,
                        lecture=lecture,
                        pairs=pairs
                    )

                    attempt = TermMatchAttempt.objects.create(game=game)

                messages.success(request, 'Your challenge is ready!')

                return redirect(
                    'term_match:term_match_game', attempt_id=attempt.pk
                )

    return render(request, 'term_match/term_match_create.html', {
        'subject_form': subject_form,
        'selected_subject': subject,
        'form': form,
    })


# Play challenge

@login_required
@never_cache
def term_match_game(request, attempt_id):
    attempt = get_attempt(request.user, attempt_id)
    game = attempt.game

    if attempt.is_completed:
        return redirect(
            'term_match:term_match_result', attempt_id=attempt.pk
        )

    pairs = remaining_pairs(attempt)

    terms = [
        {'id': pair['id'], 'text': pair['term']}
        for pair in pairs
    ]

    definitions = [
        {'id': pair['definition_id'], 'text': pair['definition']}
        for pair in pairs
    ]

    definitions.sort(
        key=lambda item: salted_hmac(
            'term-match-order',
            f"{attempt.pk}:{item['id']}"
        ).hexdigest()
    )

    matched_pairs = [
        pair for pair in game.pairs
        if pair['id'] in attempt.matched_pair_ids
    ]

    progress = (
        round(attempt.correct_matches / game.term_count * 100)
        if game.term_count else 0
    )

    return render(request, 'term_match/term_match_game.html', {
        'game': game,
        'attempt': attempt,
        'terms': terms,
        'definitions': definitions,
        'match_rows': list(zip(terms, definitions)),
        'matched_pairs': matched_pairs,
        'progress': progress,
    })


# Check matching answer

@login_required
@require_POST
@never_cache
def term_match_move(request, attempt_id):
    attempt = get_attempt(request.user, attempt_id)

    if attempt.is_completed:
        return redirect(
            'term_match:term_match_result', attempt_id=attempt.pk
        )

    form = TermMatchMoveForm(request.POST)

    if not form.is_valid():
        messages.warning(request, 'Select a term and a definition.')
        return redirect(
            'term_match:term_match_game', attempt_id=attempt.pk
        )

    term_id = form.cleaned_data['term_id']
    definition_id = form.cleaned_data['definition_id']

    pairs = remaining_pairs(attempt)

    selected_term = next(
        (pair for pair in pairs if pair['id'] == term_id),
        None
    )

    valid_definitions = {
        pair['definition_id'] for pair in pairs
    }

    if not selected_term or definition_id not in valid_definitions:
        messages.warning(request, 'This selection is no longer available.')
        return redirect(
            'term_match:term_match_game', attempt_id=attempt.pk
        )

    matched = list(attempt.matched_pair_ids)
    correct = selected_term['definition_id'] == definition_id

    if correct:
        matched.append(term_id)

    completed = len(matched) == attempt.game.term_count

    updated = TermMatchAttempt.objects.filter(
        pk=attempt.pk,
        total_moves=attempt.total_moves,
        completed_at__isnull=True
    ).update(
        matched_pair_ids=matched,
        total_moves=attempt.total_moves + 1,
        completed_at=timezone.now() if completed else None
    )

    if not updated:
        messages.warning(request, 'Please try again.')
        return redirect(
            'term_match:term_match_game', attempt_id=attempt.pk
        )

    if correct:
        messages.success(request, 'Correct match! Well done.')
    else:
        messages.error(request, 'Incorrect match. Try again!')

    page = (
        'term_match:term_match_result' if completed
        else 'term_match:term_match_game'
    )

    return redirect(page, attempt_id=attempt.pk)


# Challenge results

@login_required
@never_cache
def term_match_result(request, attempt_id):
    attempt = get_attempt(request.user, attempt_id)

    if not attempt.is_completed:
        return redirect(
            'term_match:term_match_game', attempt_id=attempt.pk
        )

    return render(request, 'term_match/term_match_result.html', {
        'attempt': attempt,
        'game': attempt.game,
    })


# Replay challenge

@login_required
@require_POST
@never_cache
def term_match_replay(request, game_id):
    game = get_object_or_404(user_games(request.user), pk=game_id)

    attempt = game.attempts.filter(
        completed_at__isnull=True
    ).first()

    if not attempt:
        attempt = TermMatchAttempt.objects.create(game=game)

    return redirect(
        'term_match:term_match_game', attempt_id=attempt.pk
    )