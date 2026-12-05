
from datetime import datetime

from agents.data_retrieval_agent import DataRetrievalAgent
from agents.metrics_analysis_agent import MetricsAnalysisAgent
from agents.news_research_agent import NewsResearchAgent


class ResearchWorkflow:

    VALID_TYPES = {
        "company",
        "market",
        "financial",
        "news",
        "all",
        "comprehensive"
    }

    def __init__(self):

        self.data_agent = DataRetrievalAgent()
        self.metrics_agent = MetricsAnalysisAgent()
        self.news_agent = None

        self.state = {}
        self.logs = []

    def log(self, agent, status, message):

        entry = {
            "agent": agent,
            "status": status,
            "message": str(message),
            "timestamp": datetime.now().isoformat()
        }

        self.logs.append(entry)
        print(f"[{status}] {agent}: {message}")

    def run_research(
        self,
        company_query,
        period="1-year",
        research_type="all"
    ):

        company_query = (company_query or "").strip()

        if not company_query:
            return {
                "status": "failed",
                "error": "Please enter a company name or stock symbol.",
                "logs": []
            }

        if research_type not in self.VALID_TYPES:
            return {
                "status": "failed",
                "error": "Invalid research category.",
                "logs": []
            }

        if research_type == "all":
            research_type = "comprehensive"

        self.logs = []

        self.state = {
            "symbol": "",
            "company_query": company_query,
            "company_name": "",
            "period": period,
            "research_type": research_type,
            "status": "running",
            "company_data": {},
            "metrics": {},
            "news": {},
            "market_news": {},
            "news_analysis": {},
            "logs": [],
            "error": ""
        }

        try:

            # ------------------------------------------
            # STEP 1: RESOLVE COMPANY
            # ------------------------------------------

            self.log(
                "Data Retrieval Agent",
                "STARTED",
                "Resolving company symbol."
            )

            resolved = self.data_agent.resolve_symbol(
                company_query
            )

            if not resolved.get("success"):
                raise ValueError(
                    resolved.get(
                        "error",
                        "Company resolution failed."
                    )
                )

            symbol = resolved["symbol"]

            company_name = (
                resolved.get("company_name")
                or company_query
            )

            self.state["symbol"] = symbol
            self.state["company_name"] = company_name

            self.log(
                "Data Retrieval Agent",
                "COMPLETED",
                f"Resolved {company_name} to {symbol}."
            )

            # ------------------------------------------
            # STEP 2: RETRIEVE COMPANY INFORMATION
            # ------------------------------------------

            company_data = self.data_agent.get_company_data(
                symbol,
                period=period,
                company_name=company_name
            )

            if not company_data.get("success"):
                raise ValueError(
                    company_data.get(
                        "error",
                        "Company data unavailable."
                    )
                )

            self.state["company_data"] = company_data

            self.log(
                "Data Retrieval Agent",
                "COMPLETED",
                "Company information retrieved."
            )

            # ------------------------------------------
            # STEP 3: FINANCIAL METRICS
            # ------------------------------------------

            needs_metrics = research_type in {
                "financial",
                "comprehensive"
            }

            if needs_metrics:

                self.log(
                    "Metrics Analysis Agent",
                    "STARTED",
                    "Calculating financial metrics."
                )

                metrics = self.metrics_agent.analyze(
                    company_data
                )

                if metrics.get("success"):

                    self.state["metrics"] = metrics

                    self.log(
                        "Metrics Analysis Agent",
                        "COMPLETED",
                        "Financial metrics calculated."
                    )

                else:

                    self.log(
                        "Metrics Analysis Agent",
                        "FAILED",
                        metrics.get(
                            "error",
                            "Metrics unavailable."
                        )
                    )

            # ------------------------------------------
            # STEP 4: RETRIEVE ONLY REQUIRED NEWS
            # ------------------------------------------

            needs_ai = research_type != "financial"

            if needs_ai:

                self.news_agent = NewsResearchAgent()

                company_articles = []
                market_articles = []

                # Company news is required for:
                # Company Analysis, Financial News,
                # and Comprehensive Research.

                if research_type in {
                    "company",
                    "news",
                    "comprehensive"
                }:

                    company_news_result = (
                        self.news_agent.get_company_news(
                            symbol,
                            limit=10
                        )
                    )

                    if company_news_result.get("success"):

                        self.state["news"] = company_news_result

                        company_articles = (
                            company_news_result.get("news", [])
                        )

                        self.log(
                            "Company News Retrieval",
                            "COMPLETED",
                            f"Retrieved {len(company_articles)} company news articles."
                        )

                    else:

                        self.log(
                            "Company News Retrieval",
                            "FAILED",
                            company_news_result.get(
                                "error",
                                "Company news unavailable."
                            )
                        )

                # Market news is required for:
                # Market Analysis and Comprehensive Research.

                if research_type in {
                    "market",
                    "comprehensive"
                }:

                    sector = company_data.get("sector")
                    industry = company_data.get("industry")

                    market_news_result = (
                        self.news_agent.get_market_news(
                            sector=sector,
                            industry=industry,
                            limit=10
                        )
                    )

                    if market_news_result.get("success"):

                        self.state["market_news"] = (
                            market_news_result
                        )

                        market_articles = (
                            market_news_result.get("news", [])
                        )

                        self.log(
                            "Market News Retrieval",
                            "COMPLETED",
                            (
                                f"Retrieved {len(market_articles)} "
                                "relevant industry articles."
                            )
                        )

                    else:

                        self.log(
                            "Market News Retrieval",
                            "FAILED",
                            market_news_result.get(
                                "error",
                                "Market news unavailable."
                            )
                        )

                # --------------------------------------
                # STEP 5: CATEGORY-SPECIFIC AI ANALYSIS
                # --------------------------------------

                self.log(
                    "AI Research Agent",
                    "STARTED",
                    f"Preparing {research_type} analysis."
                )

                analysis = self.news_agent.analyze_research(
                    company_name=company_name,
                    symbol=symbol,
                    company_data=company_data,
                    metrics=self.state["metrics"],
                    articles=company_articles,
                    market_articles=market_articles,
                    research_type=research_type
                )

                if analysis.get("success"):

                    self.state["news_analysis"] = analysis

                    self.log(
                        "AI Research Agent",
                        "COMPLETED",
                        f"{research_type} analysis completed."
                    )

                else:

                    self.log(
                        "AI Research Agent",
                        "FAILED",
                        analysis.get(
                            "error",
                            "AI analysis failed."
                        )
                    )

            # ------------------------------------------
            # STEP 6: DETERMINE WORKFLOW STATUS
            # ------------------------------------------

            has_metrics = bool(
                self.state["metrics"].get("success")
            )

            has_analysis = bool(
                self.state["news_analysis"].get("success")
            )

            if research_type == "financial":

                if has_metrics:
                    self.state["status"] = "completed"
                else:
                    self.state["status"] = "failed"
                    self.state["error"] = (
                        "Financial metrics could not be calculated."
                    )

            elif research_type == "comprehensive":

                if has_metrics and has_analysis:
                    self.state["status"] = "completed"

                elif has_metrics or has_analysis:
                    self.state["status"] = "partially_completed"

                else:
                    self.state["status"] = "failed"
                    self.state["error"] = (
                        "Comprehensive research could not be completed."
                    )

            else:

                if has_analysis:
                    self.state["status"] = "completed"
                else:
                    self.state["status"] = "failed"
                    self.state["error"] = (
                        f"{research_type.title()} analysis could not be completed."
                    )

        except Exception as error:

            self.state["status"] = "failed"
            self.state["error"] = str(error)

            self.log(
                "Research Workflow",
                "FAILED",
                error
            )

        return self._finish()

    def _finish(self):

        self.state["logs"] = self.logs

        print("\n========== WORKFLOW FINISHED ==========")
        print("Company:", self.state.get("company_name"))
        print("Symbol:", self.state.get("symbol"))
        print("Category:", self.state.get("research_type"))
        print("Status:", self.state.get("status"))

        return self.state
