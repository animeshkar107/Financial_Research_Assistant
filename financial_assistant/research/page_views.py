from django.shortcuts import render
from .models import ResearchRequest


def total_research_page(request):
    records = ResearchRequest.objects.order_by("-created_at")

    return render(request, "research/record_list.html", {
        "page_title": "Total Research",
        "page_description": "All your saved research requests.",
        "page_type": "research",
        "records": records,
    })


def companies_page(request):
    all_records = ResearchRequest.objects.order_by("-created_at")

    companies = []
    seen = set()

    for item in all_records:
        name = (item.company_name or item.research_topic or "").strip()
        symbol = (item.symbol or "").strip()

        if not name and not symbol:
            continue

        key = symbol.lower() if symbol else name.lower()

        if key not in seen:
            seen.add(key)
            companies.append(item)

    return render(request, "research/record_list.html", {
        "page_title": "Companies Analysed",
        "page_description": "Companies found in your research history.",
        "page_type": "companies",
        "records": companies,
    })


def saved_reports_page(request):
    records = (
        ResearchRequest.objects
        .filter(report_path__isnull=False)
        .exclude(report_path="")
        .order_by("-created_at")
    )

    return render(request, "research/record_list.html", {
        "page_title": "Saved Reports",
        "page_description": "Your generated PDF research reports.",
        "page_type": "reports",
        "records": records,
    })