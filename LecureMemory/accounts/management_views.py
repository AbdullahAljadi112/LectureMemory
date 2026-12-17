from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from django.db import transaction

from .permissions import is_admin, TEACHER_GROUP


User = get_user_model()


@login_required
def user_management(request):

    if not is_admin(request.user):
        raise PermissionDenied

    users = User.objects.prefetch_related(
        'groups'
    ).order_by('username')

    for member in users:

        if member.is_superuser:

            member.role = 'Admin'

        elif any(
            group.name == TEACHER_GROUP
            for group in member.groups.all()
        ):

            member.role = 'Teacher'

        else:

            member.role = 'Student'

    return render(
        request,
        'accounts/user_management.html',
        {'members': users}
    )


@login_required
@require_POST
@transaction.atomic
def update_user_role(request, pk):

    if not is_admin(request.user):
        raise PermissionDenied

    member = get_object_or_404(
        User.objects.select_for_update(),
        pk=pk
    )

    if member.is_superuser:

        messages.warning(
            request,
            'Administrator roles cannot be changed here.'
        )

        return redirect('accounts:user_management')

    role = request.POST.get('role')

    if role not in ['student', 'teacher']:

        messages.error(
            request,
            'Invalid user role.'
        )

        return redirect('accounts:user_management')

    teacher_group, _ = Group.objects.get_or_create(
        name=TEACHER_GROUP
    )

    if role == 'teacher':

        member.groups.add(teacher_group)

    else:

        member.groups.remove(teacher_group)

    messages.success(
        request,
        f'{member.username} is now a {role.title()}.'
    )

    return redirect('accounts:user_management')