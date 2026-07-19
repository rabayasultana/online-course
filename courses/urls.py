from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name="home"),
    path("query-results/", views.query_results, name="query_results"),
    path("register/", views.register, name="register"),
    path(
        "login/",
        views.login_view,
        name="login"
    ),
    path(
        "logout/",
        views.logout_view,
        name="logout",
    ),
    path("my-enrollments/", views.MyEnrollmentsView.as_view(), name="my_enrollments"),
    path(
        "password-change/",
        auth_views.PasswordChangeView.as_view(
            template_name="courses/password_change.html"
        ),
        name="password_change",
    ),

    path(
        "password-change/done/",
        auth_views.PasswordChangeDoneView.as_view(
            template_name="courses/password_change_done.html"
        ),
        name="password_change_done",
    ),

    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="courses/password_reset.html"
        ),
        name="password_reset",
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="courses/password_reset_done.html"
        ),
        name="password_reset_done",
    ),

    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="courses/password_reset_confirm.html"
        ),
        name="password_reset_confirm",
    ),

    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="courses/password_reset_complete.html"
        ),
        name="password_reset_complete",
    ),
]