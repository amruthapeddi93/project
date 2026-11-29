import logging

import yfinance as yf

logger = logging.getLogger(__name__)


def get_historical_stock_data(ticker: str, period: str):
    ticker = ticker.upper()

    # Indian stocks: try NSE first, then BSE.
    if ticker.endswith(".BO"):
        base_symbol = ticker[:-3]
        tickers_to_try = [
            f"{base_symbol}.NS",
            ticker,
        ]
    elif ticker.endswith(".NS"):
        base_symbol = ticker[:-3]
        tickers_to_try = [
            ticker,
            f"{base_symbol}.BO",
        ]
    else:
        tickers_to_try = [ticker]

    for yahoo_ticker in tickers_to_try:
        try:
            logger.info("Fetching historical data for %s", yahoo_ticker)

            data = yf.Ticker(yahoo_ticker).history(
                period=period,
                interval="1d",
                auto_adjust=False,
            )

            if data.empty:
                logger.warning("No historical data for %s", yahoo_ticker)
                continue

            data = data.reset_index()

            if "Date" not in data.columns and "Datetime" in data.columns:
                data = data.rename(columns={"Datetime": "Date"})

            required_columns = ["Date", "Open", "High", "Low", "Close", "Volume"]

            if not all(col in data.columns for col in required_columns):
                continue

            data = data[required_columns]
            data = data.dropna(subset=["Close"])

            data["Date"] = data["Date"].dt.strftime("%Y-%m-%d")

            # Preserve the actual ticker used for data retrieval.
            data.attrs["source_ticker"] = yahoo_ticker

            logger.info(
                "Retrieved %d records for %s",
                len(data),
                yahoo_ticker,
            )

            return data

        except Exception:
            logger.exception(
                "Failed to fetch historical data for %s",
                yahoo_ticker,
            )

    return None