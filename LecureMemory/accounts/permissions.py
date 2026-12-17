TEACHER_GROUP = "Teacher"


def is_admin(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.is_superuser
    )


def is_teacher(user):
    return (
        user.is_authenticated
        and user.is_active
        and user.groups.filter(name=TEACHER_GROUP).exists()
    )


def is_student(user):
    return (
        user.is_authenticated
        and user.is_active
        and not is_admin(user)
        and not is_teacher(user)
    )


def can_publish(user):
    return is_admin(user) or is_teacher(user)


def can_review_publications(user):
    return is_admin(user) or is_teacher(user)


def get_user_role(user):

    if not user.is_authenticated or not user.is_active:
        return "Guest"

    if is_admin(user):
        return "Admin"

    if is_teacher(user):
        return "Teacher"

    return "Student"