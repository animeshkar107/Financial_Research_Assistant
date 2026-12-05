
from django.db import models


class ResearchRequest(models.Model):

    RESEARCH_TYPES = [
    ("company", "Company Analysis"),
    ("market", "Market Analysis"),
    ("financial", "Financial Metrics"),
    ("news", "Financial News"),
    ("all", "All of the Above"),
]

    PERIOD_CHOICES = [
        ("1-year", "1 Year"),
        ("3-years", "3 Years"),
        ("5-years", "5 Years"),
    ]

    research_topic = models.CharField(max_length=255)

    research_type = models.CharField(
        max_length=20,
        choices=RESEARCH_TYPES
    )

    period = models.CharField(
        max_length=20,
        choices=PERIOD_CHOICES,
        default="1-year"
    )

    status = models.CharField(
        max_length=30,
        default="Pending"
    )

    symbol = models.CharField(max_length=30, blank=True)

    company_name = models.CharField(
        max_length=255,
        blank=True
    )

    result_data = models.JSONField(
        default=dict,
        blank=True
    )

    ai_summary = models.TextField(blank=True)

    report_path = models.CharField(
        max_length=500,
        blank=True
    )

    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.research_topic
