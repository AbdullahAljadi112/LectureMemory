from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', include('main.urls')),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('lectures/', include('lectures.urls')),
    path('subjects/', include('subjects.urls')),
    path('processing/', include('processing.urls')),
    path('quizzes/', include('quizzes.urls')),
]


if settings.DEBUG:
    urlpatterns += static(
        '/media/avatars/',
        document_root=settings.BASE_DIR / 'media' / 'avatars'
    )