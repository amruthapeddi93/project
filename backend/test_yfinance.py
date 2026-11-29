from datetime import date, timedelta

import yfinance as yf

end_date = date.today() + timedelta(days=1)
start_date = date.today() - timedelta(days=180)

print("yfinance version:", yf.__version__)

for ticker in ["INFY.NS", "INFY.BO"]:
    print("\nTesting:", ticker)

    try:
        data = yf.Ticker(ticker).history(
            start=start_date.isoformat(),
            end=end_date.isoformat(),
            interval="1d",
            auto_adjust=False,
        )

        print("Records:", len(data))

        if not data.empty:
            print("First date:", data.index.min())
            print("Last date:", data.index.max())

    except (ValueError, KeyError, TypeError) as error:
        print(f"Error testing {ticker}: {error}")
