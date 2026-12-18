from lectures.views import visible_lectures


def lecture_search_suggestions(request):

    if not request.user.is_authenticated:
        return {'lecture_suggestions': []}

    if not request.user.is_active:
        return {'lecture_suggestions': []}

    suggestions = (
        visible_lectures(request.user)
        .order_by('title')
        .values_list('title', flat=True)
        .distinct()[:150]
    )

    return {
        'lecture_suggestions': suggestions
    }