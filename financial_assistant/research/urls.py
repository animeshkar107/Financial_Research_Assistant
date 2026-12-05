from django.urls import path
from . import views, page_views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),

    path(
        "total-research/",
        page_views.total_research_page,
        name="total_research",
    ),

    path(
        "companies/",
        page_views.companies_page,
        name="companies",
    ),

    path(
        "saved-reports/",
        page_views.saved_reports_page,
        name="saved_reports",
    ),

    path(
        "download-report/<int:research_id>/",
        views.download_report,
        name="download_report",
    ),
]