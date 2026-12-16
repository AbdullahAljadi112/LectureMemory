from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from lectures.models import Lecture

from .models import Subject
from .forms import SubjectForm


# Read - List all subjects for the current user
@login_required
def subject_list(request):
    subjects = Subject.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'subjects/subject_list.html', {
        'subjects': subjects
    })


# Create - Add a new subject
@login_required
def subject_create(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)

        if form.is_valid():
            subject = form.save(commit=False)
            subject.user = request.user
            subject.save()

        messages.success(request, 'Subject created successfully.')

        return redirect('subjects:subject_list')
    else:
        form = SubjectForm()

    return render(request, 'subjects/subject_form.html', {
        'form': form
    })


# Update - Edit an existing subject
@login_required
def subject_update(request, pk):
    subject = get_object_or_404(
        Subject, pk=pk, user=request.user
    )

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)

        if form.is_valid():
           form.save()

           messages.success(request, 'Subject updated successfully.')

           return redirect('subjects:subject_list')
    else:
        form = SubjectForm(instance=subject)

    return render(request, 'subjects/subject_form.html', {
        'form': form
    })


# Delete - Remove an existing subject
@login_required
def subject_delete(request, pk):
    subject = get_object_or_404(
        Subject, pk=pk, user=request.user
    )

    # Check for active lecture processing
    has_active_processing = Lecture.objects.filter(
        subject=subject,
        status='processing'
    ).exists()

    if has_active_processing:

        messages.warning(
            request,
            'You cannot delete this subject while one of its lectures is being processed.'
        )

        return redirect('subjects:subject_list')

    if request.method == 'POST':
        subject.delete()

        messages.success(
            request,
            'Subject deleted successfully.'
        )

        return redirect('subjects:subject_list')

    return render(request, 'subjects/subject_confirm_delete.html', {
        'subject': subject
    })