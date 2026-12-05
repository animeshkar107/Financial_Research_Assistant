
import os
import re
import json

import yfinance as yf

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI


# Load .env from the Django project folder
BASE_DIR = Path(__file__).resolve().parent.parent / "financial_assistant"
load_dotenv(BASE_DIR / ".env")


class NewsResearchAgent:

    def __init__(self):

        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError("OpenRouter API key is missing.")

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

    # --------------------------------------------------
    # NORMALIZE NEWS ARTICLES
    # --------------------------------------------------

    def _normalize_articles(self, articles, limit=10):

        news_items = []

        for item in (articles or []):

            content = item.get("content") or item

            title = (
                content.get("title")
                or item.get("title")
                or ""
            )

            summary = (
                content.get("summary")
                or item.get("summary")
                or ""
            )

            provider = content.get("provider") or {}

            publisher = (
                provider.get("displayName")
                or item.get("publisher")
                or "Unknown"
            )

            canonical = content.get("canonicalUrl") or {}

            url = (
                canonical.get("url")
                or item.get("link")
                or ""
            )

            if title:
                news_items.append({
                    "headline": str(title).strip(),
                    "summary": str(summary).strip(),
                    "source": str(publisher).strip(),
                    "url": str(url).strip()
                })

            if len(news_items) >= limit:
                break

        return news_items

    # --------------------------------------------------
    # COMPANY NEWS
    # --------------------------------------------------

    def get_company_news(self, symbol, limit=10):

        try:

            stock = yf.Ticker(symbol.strip().upper())
            articles = stock.news or []

            news_items = self._normalize_articles(
                articles,
                limit
            )

            return {
                "success": True,
                "symbol": symbol,
                "total_articles": len(news_items),
                "news": news_items
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error),
                "news": []
            }

    # --------------------------------------------------
    # MARKET NEWS RELEVANCE FILTER
    # --------------------------------------------------

    def _normalize_text(self, value):

        value = str(value or "").lower()
        value = re.sub(r"[^a-z0-9]+", " ", value)

        return " ".join(value.split())

    def _is_market_relevant(self, article, industry, sector):

        article_text = self._normalize_text(
            article.get("headline", "") + " " +
            article.get("summary", "")
        )

        if not article_text:
            return False

        # Prefer the specific industry over the broad sector.
        topic = industry or sector

        if not topic:
            return False

        normalized_topic = self._normalize_text(topic)

        if not normalized_topic:
            return False

        # Exact industry/sector phrase match.
        if normalized_topic in article_text:
            return True

        # Require every meaningful industry keyword to appear.
        ignored_words = {
            "and", "the", "for", "with", "from",
            "industry", "industries", "sector",
            "services", "service", "other"
        }

        keywords = [
            word
            for word in normalized_topic.split()
            if len(word) >= 3 and word not in ignored_words
        ]

        if not keywords:
            return False

        return any(
    re.search(
        r"\b" + re.escape(word) + r"\b",
        article_text
    )
    for word in keywords
)

    # --------------------------------------------------
    # RETRIEVE FILTERED MARKET NEWS
    # --------------------------------------------------

    def get_market_news(self, sector, industry, limit=10):

        try:

            topic = industry or sector

            if not topic:
                return {
                    "success": False,
                    "error": (
                        "Sector and industry information are "
                        "unavailable for market news retrieval."
                    ),
                    "news": []
                }

            search_query = f"{topic} industry market"

            search = yf.Search(
                search_query,
                max_results=20,
                news_count=20
            )

            raw_articles = getattr(search, "news", []) or []

            normalized_articles = self._normalize_articles(
                raw_articles,
                limit=20
            )

            # Reject articles that do not match the industry.
            relevant_articles = [
                article
                for article in normalized_articles
                if self._is_market_relevant(
                    article,
                    industry,
                    sector
                )
            ]

            relevant_articles = relevant_articles[:limit]

            return {
                "success": True,
                "search_query": search_query,
                "total_articles": len(relevant_articles),
                "news": relevant_articles
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error),
                "news": []
            }

    # --------------------------------------------------
    # COMPANY NEWS RELEVANCE
    # --------------------------------------------------

    def is_company_relevant(self, article, company_name, symbol):

        text = self._normalize_text(
            article.get("headline", "") + " " +
            article.get("summary", "")
        )

        if not text:
            return False

        if symbol:

            symbol_text = self._normalize_text(symbol)

            if symbol_text and re.search(
                r"\b" + re.escape(symbol_text) + r"\b",
                text
            ):
                return True

        ignored_words = {
            "inc", "incorporated", "corp", "corporation",
            "company", "co", "limited", "ltd", "plc",
            "holdings", "group", "class"
        }

        words = [
            word
            for word in self._normalize_text(company_name).split()
            if len(word) > 2 and word not in ignored_words
        ]

        if not words:
            return False

        return all(
            re.search(r"\b" + re.escape(word) + r"\b", text)
            for word in words
        )

    # --------------------------------------------------
    # CATEGORY-SPECIFIC AI ANALYSIS
    # --------------------------------------------------

    def analyze_research(
        self,
        company_name,
        symbol,
        company_data,
        metrics,
        articles,
        research_type,
        market_articles=None
    ):

        if research_type == "all":
            research_type = "comprehensive"

        valid_types = {
            "company",
            "market",
            "financial",
            "news",
            "comprehensive"
        }

        if research_type not in valid_types:
            return {
                "success": False,
                "error": "Invalid research category."
            }

        if research_type == "financial":
            return {
                "success": False,
                "error": (
                    "Financial Metrics are handled by the "
                    "Metrics Analysis Agent."
                )
            }

        company_data = company_data or {}
        metrics = metrics or {}
        articles = articles or []
        market_articles = market_articles or []

        company_articles = [
            article
            for article in articles
            if self.is_company_relevant(
                article,
                company_name,
                symbol
            )
        ]

        company_profile = {
            key: company_data.get(key)
            for key in [
                "sector",
                "industry",
                "longName",
                "website",
                "country",
                "city",
                "exchange",
                "quoteType",
                "businessSummary",
                "industryKey",
                "sectorKey",
                "fullTimeEmployees"
            ]
            if company_data.get(key) not in (None, "")
        }

        # ----------------------------------------------
        # COMPANY ANALYSIS
        # ----------------------------------------------

        if research_type == "company":

            source_context = {
                "company_name": company_name,
                "stock_symbol": symbol,
                "company_profile": company_profile,
                "company_specific_news": company_articles
            }

            instructions = """
Generate ONLY a Company Analysis.

Use these headings:

1. Company Overview
2. Business Operations and Business Model
3. Products and Services
4. Sector and Industry Position
5. Company-Specific Developments
6. Business Risks and Information Gaps
7. Overall Company Assessment

Rules:
- Discuss only the selected company.
- Do not include financial metrics or stock performance.
- Do not provide general market analysis.
- Do not discuss unrelated companies.
- Use only the supplied company information and relevant news.
- Do not invent products, services, operations or strategies.
- Clearly identify missing information.
"""

        # ----------------------------------------------
        # MARKET ANALYSIS
        # ----------------------------------------------

        elif research_type == "market":

            source_context = {
                "sector": company_profile.get("sector"),
                "industry": company_profile.get("industry"),
                "relevant_industry_news": market_articles
            }

            instructions = """
Generate ONLY a Market and Industry Analysis.

Use these headings:

1. Industry Overview
2. Available Market Developments
3. Industry Trends Supported by Sources
4. Opportunities and Risks Supported by Sources
5. Information Gaps
6. Market Research Conclusion

Rules:
- Focus on the supplied industry and sector.
- Do not produce a company profile.
- Do not include stock prices or financial metrics.
- Use only the relevant industry news supplied.
- Do not invent market size, market share, competitors or forecasts.
- Do not treat an individual company announcement as proof of
  an entire industry's condition.
- If there are no relevant articles, state that clearly.
- Do not fill missing information with assumptions.
"""

        # ----------------------------------------------
        # FINANCIAL NEWS
        # ----------------------------------------------

        elif research_type == "news":

            source_context = {
                "company_name": company_name,
                "stock_symbol": symbol,
                "company_specific_news": company_articles
            }

            instructions = """
Generate ONLY a Financial News Analysis.

Use these headings:

1. Important Company News
2. Positive Developments
3. Negative Developments
4. Neutral Developments
5. Overall News Sentiment
6. News Research Conclusion

Rules:
- Focus only on relevant news about the selected company.
- Do not generate a company profile.
- Do not generate a financial metrics report.
- Do not assume headlines prove financial impact.
- If no relevant articles are available, state that clearly.
"""

        # ----------------------------------------------
        # COMPREHENSIVE ANALYSIS
        # ----------------------------------------------

        else:

            source_context = {
                "company_name": company_name,
                "stock_symbol": symbol,
                "company_profile": company_profile,
                "financial_metrics": metrics,
                "company_specific_news": company_articles,
                "relevant_industry_news": market_articles
            }

            instructions = """
Generate a Comprehensive Financial Research Report.

MANDATORY:
You MUST include ALL seven sections below.
Never skip, merge, or remove any section.

1. Company Analysis
   - Company overview
   - Business operations and industry position
   - Company-specific developments

2. Market and Industry Analysis
   - Industry overview
   - Relevant market developments
   - Industry trends supported by available sources
   - Industry opportunities and risks
   - If relevant market news is unavailable, explicitly state:
     "Insufficient relevant market news was available for analysis."
   - Never omit this section, even if market_articles is empty.

3. Financial Performance
   - Analyze only the supplied financial metrics.
   - Explain unavailable metrics where necessary.

4. Financial News Analysis
   - Important company news
   - Positive, negative and neutral developments
   - Overall news sentiment

5. Key Findings

6. Risks and Information Gaps

7. Overall Research Conclusion

Rules:
- Keep all seven sections separate.
- Distinguish company-specific developments from industry-wide developments.
- Use supplied market news for market analysis.
- Do not treat an individual company announcement as proof of an
  entire industry's condition.
- Distinguish retrieved facts from calculated metrics.
- Do not invent missing information, figures, trends or forecasts.
- Do not make buy, sell or investment recommendations.

"""

        # ----------------------------------------------
        # AI PROMPT
        # ----------------------------------------------

        prompt = f"""
You are a factual financial research analyst.

Research Target: {company_name}
Stock Symbol: {symbol}

SELECTED CATEGORY: {research_type}

CATEGORY INSTRUCTIONS:
{instructions}

SOURCE INFORMATION:
{json.dumps(source_context, indent=2, default=str)}

GENERAL RULES:

- Follow the selected category exactly.
- For comprehensive research, include all seven mandatory sections.
- Never omit Market and Industry Analysis in comprehensive research.
- If market information is unavailable, explain the information gap
  instead of inventing market developments.- Use only the supplied source information.
- Do not invent facts, statistics, figures or predictions.
- Clearly identify unavailable information.
- Do not make buy, sell or investment recommendations.
- Avoid repeating information.
- Use professional headings and concise explanations.
"""

        try:

            response = self.client.chat.completions.create(
                model="openrouter/free",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a strict category-specific financial "
                            "research analyst. Follow the selected category "
                            "exactly. Never fabricate information."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1
            )

            analysis = response.choices[0].message.content

            if not analysis:
                raise ValueError("The AI returned an empty analysis.")

            return {
                "success": True,
                "company": company_name,
                "symbol": symbol,
                "research_type": research_type,
                "analysis": analysis,
                "company_articles_analyzed": len(company_articles),
                "market_articles_analyzed": len(market_articles)
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

