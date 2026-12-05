
import pandas as pd
import numpy as np


class MetricsAnalysisAgent:

    def analyze(self, company_data):

        try:
            if not company_data.get("success"):
                return {
                    "success": False,
                    "error": "Valid company data is required."
                }

            history = pd.DataFrame(
                company_data.get("history", [])
            )

            if history.empty or "Close" not in history.columns:
                return {
                    "success": False,
                    "error": "Historical closing prices are unavailable."
                }

            # Clean price and volume data together.
            history["Close"] = pd.to_numeric(
                history["Close"], errors="coerce"
            )

            if "Volume" in history.columns:
                history["Volume"] = pd.to_numeric(
                    history["Volume"], errors="coerce"
                )
            else:
                history["Volume"] = np.nan

            history = history.dropna(subset=["Close"])
            history = history[
                history["Close"] > 0
            ].copy()

            if len(history) < 2:
                return {
                    "success": False,
                    "error": "Insufficient historical data for analysis."
                }

            closing_prices = history["Close"]

            daily_returns = (
                closing_prices.pct_change().dropna()
            )

            first_price = closing_prices.iloc[0]
            latest_price = closing_prices.iloc[-1]

            total_return = (
                (latest_price - first_price) / first_price
            ) * 100

            volatility = (
                daily_returns.std(ddof=1)
                * np.sqrt(252)
                * 100
            )

            valid_volume = history["Volume"].dropna()

            average_volume = (
                round(float(valid_volume.mean()), 2)
                if not valid_volume.empty else None
            )

            metrics = {
                "success": True,
                "symbol": company_data.get("symbol"),
                "company_name": company_data.get("company_name"),

                "starting_price": round(
                    float(first_price), 2
                ),

                "latest_price": round(
                    float(latest_price), 2
                ),

                "total_return_percent": round(
                    float(total_return), 2
                ),

                "highest_price": round(
                    float(closing_prices.max()), 2
                ),

                "lowest_price": round(
                    float(closing_prices.min()), 2
                ),

                "average_daily_volume": average_volume,

                "annualized_volatility_percent": (
                    round(float(volatility), 2)
                    if pd.notna(volatility) else None
                ),

                "moving_average_50": (
                    round(float(closing_prices.tail(50).mean()), 2)
                    if len(closing_prices) >= 50 else None
                ),

                "moving_average_200": (
                    round(float(closing_prices.tail(200).mean()), 2)
                    if len(closing_prices) >= 200 else None
                )
            }

            return metrics

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }
