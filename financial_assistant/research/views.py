

import sys
from pathlib import Path
import json
import re
from django.core.serializers.json import DjangoJSONEncoder
from django.shortcuts import render, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import FileResponse, Http404

from .models import ResearchRequest


# --------------------------------------------------
# PROJECT PATH AND AGENT IMPORTS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from workflow.research_workflow import ResearchWorkflow
from agents.report_generation_agent import ReportGenerationAgent


# --------------------------------------------------
# HELPER: NORMALIZE NEWS DATA
# --------------------------------------------------

def normalize_news(news):

    if isinstance(news, dict):
        news = news.get("news", [])

    if not isinstance(news, list):
        return []

    normalized_articles = []

    for article in news:

        if not isinstance(article, dict):
            continue

        article = article.copy()

        # Normalize headline
        article["headline"] = (
            article.get("headline")
            or article.get("title")
            or "Untitled"
        )

        # Normalize URL
        url = str(article.get("url") or "").strip()

        match = re.fullmatch(
            r"\[.*?\]\((https?://[^)]+)\)",
            url
        )

        if match:
            url = match.group(1)

        article["url"] = url

        normalized_articles.append(article)

    return normalized_articles

# --------------------------------------------------
# HELPER: PREPARE RESEARCH DATA
# --------------------------------------------------

def prepare_research_result(record):

    data = record.result_data or {}

    metrics = data.get("metrics") or {}

    # Support older flat metrics structure
    if not metrics and data.get("starting_price") is not None:
        metrics = data

    company_data = data.get("company_data") or {
        "company_name": record.company_name,
        "symbol": record.symbol
    }

    news = normalize_news(data.get("news"))
    market_news = normalize_news(data.get("market_news"))

    news_analysis = data.get("news_analysis") or {}

    if not isinstance(news_analysis, dict):
        news_analysis = {}

    return {
        "record": record,
        "company_data": company_data,
        "research_type": data.get(
            "research_type",
            record.research_type
        ),
        "metrics": metrics,
        "news": news,
        "market_news": market_news,
        "news_analysis": news_analysis,
        "ai_summary": (
            record.ai_summary
            or news_analysis.get("analysis", "")
        )
    }


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------
@require_http_methods(["GET", "POST"])
def dashboard(request):

    research_result = None
    report_url = None

    # Mark previously interrupted research
    if request.method == "GET":
        ResearchRequest.objects.filter(
            status="Running"
        ).update(
            status="Failed",
            error_message=(
                "Research was interrupted because the server "
                "was stopped before completion."
            )
        )

    if request.method == "POST":

        topic = request.POST.get(
            "research_topic", ""
        ).strip()

        research_type = request.POST.get(
            "research_type", ""
        ).strip()

        period = request.POST.get(
            "period", "1-year"
        ).strip()

        valid_types = dict(ResearchRequest.RESEARCH_TYPES)
        valid_periods = dict(ResearchRequest.PERIOD_CHOICES)
        # ------------------------------------------
        # VALIDATE INPUT
        # ------------------------------------------

        if not topic:

            messages.error(
                request,
                "Please enter a research topic."
            )

        elif research_type not in valid_types:

            messages.error(
                request,
                "Please select a valid research category."
            )

        elif period not in valid_periods:

            messages.error(
                request,
                "Please select a valid analysis period."
            )

        else:
            effective_research_type = (
    "comprehensive"
    if research_type == "all"
    else research_type
)

            record = ResearchRequest.objects.create(
                research_topic=topic,
                research_type=research_type,
                period=period,
                status="Running"
            )

            try:

                # ----------------------------------
                # STEP 1: RUN RESEARCH WORKFLOW
                # ----------------------------------

                workflow = ResearchWorkflow()

                result = workflow.run_research(
    topic,
    period=period,
    research_type=effective_research_type
)

                if not isinstance(result, dict):
                    raise ValueError(
                        "The research workflow returned an invalid result."
                    )

                workflow_status = str(
                    result.get("status", "")
                ).lower()

                if workflow_status not in [
                    "completed",
                    "partially_completed"
                ]:
                    raise ValueError(
                        result.get(
                            "error",
                            "Research workflow failed."
                        )
                    )

                # ----------------------------------
                # STEP 2: EXTRACT RESULTS
                # ----------------------------------

                company_data = (
                    result.get("company_data") or {}
                )

                metrics = (
                    result.get("metrics") or {}
                )

                news = result.get("news") or []

                market_news = (
                    result.get("market_news") or []
                )

                news_analysis = (
                    result.get("news_analysis") or {}
                )

                # ----------------------------------
                # STEP 3: NORMALIZE NEWS
                # ----------------------------------

                news_items = normalize_news(news)

                market_news_items = normalize_news(
                    market_news
                )

                # ----------------------------------
                # STEP 4: SAVE COMPANY INFORMATION
                # ----------------------------------

                record.company_name = (
                    company_data.get("company_name")
                    or company_data.get("longName")
                    or result.get("company_name")
                    or result.get("company_query")
                    or topic
                )

                record.symbol = (
                    result.get("symbol")
                    or company_data.get("symbol")
                    or ""
                )

                # ----------------------------------
                # STEP 5: SAVE RESEARCH DATA
                # ----------------------------------

                research_data = {
    "company_data": company_data,
    "research_type": effective_research_type,
    "metrics": metrics,
    "news": news_items,
    "market_news": market_news_items,
    "news_analysis": news_analysis,
    "workflow_logs": result.get("logs", []),
    "period": period
}

                record.result_data = json.loads(
                    json.dumps(
                        research_data,
                        cls=DjangoJSONEncoder
                    )
                )

                # ----------------------------------
                # STEP 6: SAVE AI ANALYSIS
                # ----------------------------------

                if (
                    isinstance(news_analysis, dict)
                    and news_analysis.get("success")
                ):

                    record.ai_summary = (
                        news_analysis.get("analysis", "")
                    )

                else:

                    record.ai_summary = ""

                record.save()

                # ----------------------------------
                # STEP 7: GENERATE PDF FOR ALL TYPES
                # ----------------------------------

                report_agent = ReportGenerationAgent()

                # Prepare complete research data for PDF
                pdf_data = result.copy()

                pdf_data["research_type"] = effective_research_type
                pdf_data["period"] = period
                pdf_data["status"] = workflow_status

                pdf_data["company_data"] = company_data
                pdf_data["metrics"] = metrics
                pdf_data["news"] = news_items
                pdf_data["market_news"] = market_news_items
                pdf_data["news_analysis"] = news_analysis

                # Pass the exact AI summary displayed on dashboard
                pdf_data["ai_summary"] = (
                    record.ai_summary
                    or (
                        news_analysis.get("analysis", "")
                        if isinstance(news_analysis, dict)
                        else ""
                    )
                )

                report = report_agent.generate_report(pdf_data)

                if not isinstance(report, dict):

                    report = {
                        "success": False,
                        "error": "PDF generation returned an invalid result."
                    }

                if report.get("success"):

                    record.report_path = report.get("file_path", "")

                    if workflow_status == "completed":
                        record.status = "Completed"
                    else:
                        record.status = "Partial"

                    record.error_message = ""

                    messages.success(
                        request,
                        "Research completed and PDF report generated successfully."
                    )

                else:

                    record.report_path = ""
                    record.status = "Partial"

                    record.error_message = (
                        "Research completed, but PDF generation failed: "
                        + str(report.get("error", "Unknown PDF error."))
                    )

                    messages.warning(
                        request,
                        "Research results are available, but PDF generation failed."
                    )

                record.save()
                # ----------------------------------
                # STEP 8: DISPLAY CURRENT SEARCH
                # ----------------------------------

                research_result = prepare_research_result(
                    record
                )

                report_url = (
                    record.id
                    if record.report_path
                    else None
                )

            except Exception as error:

                record.status = "Failed"
                record.error_message = str(error)
                record.save()

                messages.error(
                    request,
                    f"Research failed: {error}"
                )

    # ----------------------------------------------
    # LOAD RECENT RESEARCH HISTORY
    # ----------------------------------------------

    recent_research = (
        ResearchRequest.objects
        .order_by("-created_at")[:10]
    )

    # ----------------------------------------------
    # DASHBOARD CONTEXT
    # ----------------------------------------------

    context = {
        "recent_research": recent_research,

        "total_research": (
            ResearchRequest.objects.count()
        ),

        "total_companies": (
            ResearchRequest.objects
            .exclude(symbol="")
            .values("symbol")
            .distinct()
            .count()
        ),

        "saved_reports": (
            ResearchRequest.objects
            .exclude(report_path="")
            .count()
        ),

        "research_result": research_result,
        "report_url": report_url
    }

    return render(
        request,
        "research/dashboard.html",
        context
    )


# --------------------------------------------------
# DOWNLOAD PDF REPORT
# --------------------------------------------------

def download_report(request, research_id):

    record = get_object_or_404(
        ResearchRequest,
        id=research_id
    )

    if not record.report_path:
        raise Http404(
            "Report is not available."
        )

    file_path = Path(
        record.report_path
    ).resolve()

    reports_directory = (
        PROJECT_ROOT / "reports"
    ).resolve()

    # Ensure the file is inside the reports directory
    try:

        file_path.relative_to(
            reports_directory
        )

    except ValueError:

        raise Http404(
            "Invalid report location."
        )

    if not file_path.is_file():

        raise Http404(
            "PDF report file was not found."
        )

    return FileResponse(
        open(file_path, "rb"),
        as_attachment=True,
        filename=file_path.name,
        content_type="application/pdf"
    )
