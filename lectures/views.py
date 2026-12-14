
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Lecture
from .forms import LectureForm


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

            return redirect('lecture_list')

    else:
        form = LectureForm(user=request.user)

    return render(
        request,
        'lectures/create_lecture.html',
        {'form': form}
    )


@login_required
def lecture_list(request):

    lectures = Lecture.objects.filter(
        user=request.user
    ).select_related('subject').order_by('-created_at')

    return render(
        request,
        'lectures/lecture_list.html',
        {'lectures': lectures}
    )
