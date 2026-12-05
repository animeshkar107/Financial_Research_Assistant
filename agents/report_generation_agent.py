
from pathlib import Path
from datetime import datetime
import re

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


class ReportGenerationAgent:

    def __init__(self):

        self.project_dir = Path(__file__).resolve().parent.parent
        self.report_dir = self.project_dir / "reports"

        self.report_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------
    # CLEAN PDF TEXT
    # ------------------------------------------

    def clean_text(self, value):

        if value is None:
            return ""

        if isinstance(value, (dict, list)):
            value = str(value)

        value = str(value)

        replacements = {
            "\u25A0": "-",
            "\u25AA": "-",
            "\u25AB": "-",
            "\u25FB": "-",
            "\u25FC": "-",
            "\u2011": "-",
            "\u2013": "-",
            "\u2014": "-",
            "\u2212": "-",
            "\u00A0": " ",
            "\u200B": "",
            "\uFEFF": "",
            "\uFFFD": "-",
            "\u2248": "approximately",
            "₹": "INR ",
            "€": "EUR ",
            "£": "GBP ",
            "’": "'",
            "“": '"',
            "”": '"',
            "•": "-"
        }

        for old, new in replacements.items():
            value = value.replace(old, new)

        return value

    # ------------------------------------------
    # SAFE PDF TEXT
    # ------------------------------------------

    def safe_text(self, value):

        return escape(self.clean_text(value))

    # ------------------------------------------
    # NORMALIZE NEWS ARTICLES
    # ------------------------------------------

    def normalize_articles(self, articles):

        if isinstance(articles, dict):
            articles = articles.get("news", [])

        if not isinstance(articles, list):
            return []

        return [
            article for article in articles
            if isinstance(article, dict)
        ]

    # ------------------------------------------
    # ADD HEADINGS
    # ------------------------------------------

    def add_heading(self, story, text, heading_style):

        story.append(
            Paragraph(
                self.safe_text(text),
                heading_style
            )
        )

    # ------------------------------------------
    # ADD BODY TEXT
    # ------------------------------------------

    def add_text(self, story, text, body_style):

        if text is None or str(text).strip() == "":
            return

        text = self.clean_text(text)

        for paragraph in text.splitlines():

            paragraph = paragraph.strip()

            if paragraph:

                story.append(
                    Paragraph(
                        self.safe_text(
                            paragraph.replace("**", "")
                        ),
                        body_style
                    )
                )

                story.append(Spacer(1, 5))

    # ------------------------------------------
    # GENERATE PDF REPORT
    # ------------------------------------------

    def generate_report(self, research_result):

        try:

            if not isinstance(research_result, dict):
                raise ValueError("Invalid research result.")

            # ------------------------------------------
            # EXTRACT RESEARCH INFORMATION
            # ------------------------------------------

            symbol = (
                research_result.get("symbol")
                or "UNKNOWN"
            )

            company_data = (
                research_result.get("company_data") or {}
            )

            if not isinstance(company_data, dict):
                company_data = {}

            metrics = (
                research_result.get("metrics") or {}
            )

            if not isinstance(metrics, dict):
                metrics = {}

            research_type = (
                research_result.get("research_type")
                or "comprehensive"
            )

            period = research_result.get(
                "period",
                "Not specified"
            )

            news = self.normalize_articles(
                research_result.get("news")
            )

            market_news = self.normalize_articles(
                research_result.get("market_news")
            )

            news_analysis = (
                research_result.get("news_analysis") or {}
            )

            if not isinstance(news_analysis, dict):
                news_analysis = {}

            # Support alternative analysis fields
            analysis_text = (
                research_result.get("ai_summary")
                or news_analysis.get("analysis")
                or research_result.get("market_analysis")
                or research_result.get("analysis")
                or research_result.get("summary")
                or ""
            )

            if not isinstance(analysis_text, str):
                analysis_text = str(analysis_text)

            company_name = (
                company_data.get("company_name")
                or company_data.get("longName")
                or research_result.get("company_name")
                or research_result.get("company_query")
                or symbol
            )

            # ------------------------------------------
            # CREATE PDF FILE
            # ------------------------------------------

            timestamp = datetime.now()

            safe_symbol = re.sub(
                r"[^A-Za-z0-9_-]+",
                "_",
                str(symbol)
            )

            filename = (
                f"{safe_symbol}_research_report_"
                f"{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.pdf"
            )

            file_path = self.report_dir / filename

            document = SimpleDocTemplate(
                str(file_path),
                pagesize=A4,
                rightMargin=45,
                leftMargin=45,
                topMargin=45,
                bottomMargin=45
            )

            # ------------------------------------------
            # PDF STYLES
            # ------------------------------------------

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "ReportTitle",
                parent=styles["Title"],
                fontName="Helvetica-Bold",
                textColor=colors.HexColor("#154C6F"),
                fontSize=20,
                spaceAfter=15
            )

            heading_style = ParagraphStyle(
                "SectionHeading",
                parent=styles["Heading2"],
                fontName="Helvetica-Bold",
                textColor=colors.HexColor("#154C6F"),
                spaceBefore=15,
                spaceAfter=8
            )

            body_style = ParagraphStyle(
                "ReportBody",
                parent=styles["BodyText"],
                fontName="Helvetica",
                fontSize=9,
                leading=14
            )

            table_header_style = ParagraphStyle(
                "MetricsHeader",
                parent=body_style,
                fontName="Helvetica-Bold",
                textColor=colors.white
            )

            table_body_style = ParagraphStyle(
                "MetricsBody",
                parent=body_style,
                fontSize=8,
                leading=12
            )

            story = []

            # ------------------------------------------
            # REPORT HEADER
            # ------------------------------------------

            story.append(
                Paragraph(
                    "Financial Research Report",
                    title_style
                )
            )

            self.add_text(
                story,
                f"Company: {company_name}",
                body_style
            )

            self.add_text(
                story,
                f"Stock Symbol: {symbol}",
                body_style
            )

            self.add_text(
                story,
                f"Research Category: {research_type.replace('_', ' ').title()}",
                body_style
            )

            self.add_text(
                story,
                f"Analysis Period: {period}",
                body_style
            )

            self.add_text(
                story,
                f"Generated: {timestamp.strftime('%d %B %Y, %H:%M')}",
                body_style
            )

            story.append(Spacer(1, 15))

            # ------------------------------------------
            # FINANCIAL METRICS
            # ------------------------------------------

            metric_labels = {
                "starting_price": "Starting Price",
                "latest_price": "Latest Historical Closing Price",
                "total_return_percent": "Price Return (%)",
                "highest_price": "Highest Closing Price",
                "lowest_price": "Lowest Closing Price",
                "average_daily_volume": "Average Daily Volume",
                "annualized_volatility_percent": "Annualized Volatility (%)",
                "moving_average_50": "50-Day Moving Average",
                "moving_average_200": "200-Day Moving Average"
            }

            available_metrics = [
                [
                    self.clean_text(label),
                    self.clean_text(metrics[key])
                ]
                for key, label in metric_labels.items()
                if metrics.get(key) is not None
            ]

            if available_metrics:

                self.add_heading(
                    story,
                    "Financial Metrics",
                    heading_style
                )

                table_data = [
                    [
                        Paragraph("Metric", table_header_style),
                        Paragraph("Value", table_header_style)
                    ]
                ]

                for label, value in available_metrics:

                    table_data.append([
                        Paragraph(
                            self.safe_text(label),
                            table_body_style
                        ),
                        Paragraph(
                            self.safe_text(value),
                            table_body_style
                        )
                    ])

                metrics_table = Table(
                    table_data,
                    colWidths=[
                        3.5 * inch,
                        2.5 * inch
                    ],
                    repeatRows=1
                )

                metrics_table.setStyle(
                    TableStyle([
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            colors.HexColor("#154C6F")
                        ),
                        (
                            "TEXTCOLOR",
                            (0, 0),
                            (-1, 0),
                            colors.white
                        ),
                        (
                            "GRID",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            colors.grey
                        ),
                        (
                            "PADDING",
                            (0, 0),
                            (-1, -1),
                            7
                        ),
                        (
                            "VALIGN",
                            (0, 0),
                            (-1, -1),
                            "MIDDLE"
                        )
                    ])
                )

                story.append(metrics_table)

            # ------------------------------------------
            # RESEARCH SUMMARY
            # ------------------------------------------

            normalized_type = (
                str(research_type)
                .lower()
                .replace("_", " ")
                .strip()
            )

            if "news" in normalized_type:
                summary_heading = "Financial News Analysis"

            elif "market" in normalized_type:
                summary_heading = "Market Analysis"

            elif "company" in normalized_type:
                summary_heading = "Company Analysis"

            else:
                summary_heading = "AI Research Summary"

            self.add_heading(
                story,
                summary_heading,
                heading_style
            )

            if analysis_text:

                self.add_text(
                    story,
                    analysis_text,
                    body_style
                )

            else:

                self.add_text(
                    story,
                    "No separate research summary was available.",
                    body_style
                )

            # ------------------------------------------
            # ADDITIONAL RESEARCH INSIGHTS
            # ------------------------------------------

            for key, heading in [
                ("insights", "Research Insights"),
                ("market_overview", "Market Overview"),
                ("recommendations", "Additional Observations")
            ]:

                value = research_result.get(key)

                if value:

                    self.add_heading(
                        story,
                        heading,
                        heading_style
                    )

                    self.add_text(
                        story,
                        value,
                        body_style
                    )

            # ------------------------------------------
            # GENERATE PDF
            # ------------------------------------------

            document.build(story)

            if not file_path.is_file():
                raise FileNotFoundError(
                    "PDF file was not created."
                )

            if file_path.stat().st_size == 0:
                raise ValueError(
                    "Generated PDF is empty."
                )

            return {
                "success": True,
                "filename": filename,
                "file_path": str(file_path)
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }
