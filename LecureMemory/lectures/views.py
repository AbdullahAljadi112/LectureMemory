from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Lecture
from .forms import LectureForm


@login_required
def lecture_list(request):
    lectures = Lecture.objects.filter(
        user=request.user
    ).select_related(
        'subject'
    ).order_by('-created_at')

    return render(request, 'lectures/lecture_list.html', {
        'lectures': lectures
    })


@login_required
def create_lecture(request):
    if request.method == 'POST':
        form = LectureForm(
            request.POST,
            request.FILES,
            user=request.user
        )

        if form.is_valid():
            lecture = form.save(commit=False)
            lecture.user = request.user
            lecture.save()

            messages.success(
                request,
                'Lecture uploaded successfully.'
            )

            return redirect(
                'lectures:lecture_detail',
                pk=lecture.pk
            )
    else:
        form = LectureForm(user=request.user)

    return render(request, 'lectures/create_lecture.html', {
        'form': form
    })




@login_required
def lecture_detail(request, pk):
    lecture = get_object_or_404(
        Lecture.objects.select_related('subject'),
        pk=pk,
        user=request.user
    )

    pdf_available = (
        bool(lecture.pdf_file) and
        lecture.pdf_file.storage.exists(lecture.pdf_file.name)
    )

    video_available = (
        bool(lecture.video_file) and
        lecture.video_file.storage.exists(lecture.video_file.name)
    )

    return render(request, 'lectures/lecture_detail.html', {
        'lecture': lecture,
        'pdf_available': pdf_available,
        'video_available': video_available,
    })



@login_required
def edit_lecture(request, pk):
    lecture = get_object_or_404(
        Lecture,
        pk=pk,
        user=request.user
    )

    # Prevent editing during AI processing
    if lecture.status == 'processing':

        messages.warning(
            request,
            'You cannot edit this lecture while AI processing is running.'
        )

        return redirect(
            'lectures:lecture_detail',
            pk=lecture.pk
        )

    if request.method == 'POST':
        form = LectureForm(
            request.POST,
            request.FILES,
            instance=lecture,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Lecture updated successfully.'
            )

            return redirect(
                'lectures:lecture_detail',
                pk=lecture.pk
            )
    else:
        form = LectureForm(
            instance=lecture,
            user=request.user
        )

    return render(request, 'lectures/edit_lecture.html', {
        'form': form,
        'lecture': lecture
    })


@login_required
def delete_lecture(request, pk):
    lecture = get_object_or_404(
        Lecture,
        pk=pk,
        user=request.user
    )

    # Prevent deleting during AI processing
    if lecture.status == 'processing':

        messages.warning(
            request,
            'You cannot delete this lecture while AI processing is running.'
        )

        return redirect(
            'lectures:lecture_detail',
            pk=lecture.pk
        )

    if request.method == 'POST':
        lecture.delete()

        messages.success(
            request,
            'Lecture deleted successfully.'
        )

        return redirect('lectures:lecture_list')

    return render(request, 'lectures/delete_lecture.html', {
        'lecture': lecture
    })