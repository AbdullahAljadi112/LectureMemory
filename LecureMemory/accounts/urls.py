
from django.urls import path, reverse_lazy
from django.views.generic import RedirectView
from django.contrib.auth import views as auth_views

from . import views,management_views

app_name = "accounts"

urlpatterns = [
    path(
        "",
        RedirectView.as_view(pattern_name="accounts:login"),
        name="index",
    ),

    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),

    path("profile/edit/",views.edit_profile_view,name="edit_profile",),

    path(
        "profile/change-password/",
        views.change_password_view,
        name="change_password",
    ),

    # Password Reset

    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="accounts/password_reset.html",
            email_template_name="accounts/password_reset_email.html",
            subject_template_name="accounts/password_reset_subject.txt",
            success_url=reverse_lazy("accounts:password_reset_done"),
            extra_context={"step": "request"},
        ),
        name="password_reset",
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset.html",
            extra_context={"step": "done"},
        ),
        name="password_reset_done",
    ),

    path(
        "password-reset/confirm/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="accounts/password_reset.html",
            success_url=reverse_lazy("accounts:password_reset_complete"),
            extra_context={"step": "confirm"},
        ),
        name="password_reset_confirm",
    ),

    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset.html",
            extra_context={"step": "complete"},
        ),
        name="password_reset_complete",
    ),
    path(
    "profile/avatar/upload/",
    views.upload_avatar_view,
    name="upload_avatar",
    ),

    path(
        "profile/avatar/remove/",
        views.remove_avatar_view,
        name="remove_avatar",
    ),
path(
    'users/',
    management_views.user_management,
    name='user_management'
),

path(
    'users/<int:pk>/role/',
    management_views.update_user_role,
    name='update_user_role'
),

]
