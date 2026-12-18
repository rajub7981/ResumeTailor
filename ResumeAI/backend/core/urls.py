from django.urls import path

from . import views

urlpatterns = [
    path("auth/register/", views.register),
    path("auth/login/", views.login),
    path("auth/logout/", views.logout),
    path("profile/", views.profile),
    path("profile/password/", views.change_password),
    path("dashboard/", views.dashboard),
    path("resumes/", views.resumes),
    path("resumes/<int:pk>/", views.resume_detail),
    path("resumes/<int:pk>/download/", views.resume_download),
    path("jobs/", views.jobs),
    path("jobs/<int:pk>/", views.job_detail),
    path("analyses/", views.analyses),
    path("analyses/<int:pk>/", views.analysis_detail),
    path("analyses/<int:pk>/suggestions/", views.suggestions),
    path("analyses/<int:pk>/tailored/", views.tailored),
    path("analyses/<int:pk>/export/<str:kind>/", views.export_resume),
    path("analyses/<int:pk>/report/", views.export_report),
    path("ai-status/", views.ai_status),
]
