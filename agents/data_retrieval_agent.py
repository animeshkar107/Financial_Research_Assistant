
import time
import yfinance as yf


class DataRetrievalAgent:

    PERIOD_MAPPING = {
        "1-year": "1y",
        "3-years": "3y",
        "5-years": "5y"
    }

    # ------------------------------------------
    # RESOLVE COMPANY NAME TO STOCK SYMBOL
    # ------------------------------------------

    def resolve_symbol(self, company_query):

        query = company_query.strip()

        if not query:
            return {
                "success": False,
                "error": "Please enter a company name or stock symbol."
            }

        last_error = None

        for attempt in range(3):

            try:
                search = yf.Search(query)
                quotes = search.quotes or []

                # Prefer an exact ticker match
                for quote in quotes:

                    symbol = quote.get("symbol", "")

                    if (
                        quote.get("quoteType") == "EQUITY"
                        and symbol.upper() == query.upper()
                    ):
                        return {
                            "success": True,
                            "symbol": symbol,
                            "company_name": (
                                quote.get("longname")
                                or quote.get("shortname")
                                or query
                            )
                        }

                # Otherwise select the first equity result
                for quote in quotes:

                    if quote.get("quoteType") == "EQUITY":

                        symbol = quote.get("symbol")

                        if not symbol:
                            continue

                        return {
                            "success": True,
                            "symbol": symbol,
                            "company_name": (
                                quote.get("longname")
                                or quote.get("shortname")
                                or query
                            )
                        }

                return {
    "success": False,
    "error": (
        f"No publicly traded stock symbol was found for '{query}'. "
        "This application currently supports publicly listed companies only."
    )
}

            except Exception as error:

                last_error = error

                if attempt < 2:
                    time.sleep(3)

        return {
            "success": False,
            "error": (
                "Unable to connect to Yahoo Finance while resolving "
                f"'{query}'. Last error: {last_error}"
            )
        }

    # ------------------------------------------
    # RETRIEVE HISTORICAL FINANCIAL DATA
    # ------------------------------------------

    def get_company_data(self, symbol, period="1-year", company_name=None):

        if not symbol or not isinstance(symbol, str):
            return {
                "success": False,
                "error": "A valid stock symbol is required."
            }

        symbol = symbol.strip().upper()

        yahoo_period = self.PERIOD_MAPPING.get(period)

        if not yahoo_period:
            return {
                "success": False,
                "error": "Invalid analysis period."
            }

        history = None
        last_error = None

        for attempt in range(3):

            try:

                stock = yf.Ticker(symbol)

                history = stock.history(
                    period=yahoo_period,
                    auto_adjust=False
                )

                if history is not None and not history.empty:
                    break

                last_error = (
                    f"No historical price data returned for {symbol}."
                )

            except Exception as error:

                last_error = error

            if attempt < 2:
                time.sleep(3)

        if history is None or history.empty:

            return {
                "success": False,
                "error": (
                    f"Unable to retrieve historical data for {symbol}. "
                    f"Last error: {last_error}"
                )
            }

        # --------------------------------------
        # COMPANY INFORMATION
        # --------------------------------------

        try:
            info = stock.info or {}
        except Exception:
            info = {}

        latest_price = float(history["Close"].iloc[-1])

        company_data = {
            "success": True,
            "symbol": symbol,

            "company_name": (
                info.get("longName")
                or company_name
                or symbol
            ),

            "sector": info.get("sector") or "Not available",

            "industry": info.get("industry") or "Not available",

            "currency": info.get("currency") or "Not available",

            "current_price": (
                info.get("currentPrice")
                or latest_price
            ),

            "previous_close": info.get("previousClose"),

            "market_cap": info.get("marketCap"),

            "analysis_period": period,

            "history": history.reset_index().to_dict(
                orient="records"
            )
        }

        return company_data
