from .permissions import get_user_role


def user_permissions(request):

    role = get_user_role(request.user)

    return {
        'current_user_role': role,
        'can_review_publications': role in [
            'Teacher',
            'Admin',
        ],
    }