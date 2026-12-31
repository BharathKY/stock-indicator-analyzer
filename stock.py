# Stock indicator analyzer. Run: python stock.py INFY.NS
import sys
import yfinance as yf

def add_indicators(df):
    close = df["Close"]
    df["EMA20"] = close.ewm(span=20, adjust=False).mean()

    # RSI: compares recent gains with recent losses
    change = close.diff()
    gain = change.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-change.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    df["RSI"] = 100 - 100 / (1 + gain / loss)

    # MACD: difference between a fast and a slow average
    df["MACD"] = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()

    # Bollinger Bands: 20-day average plus/minus 2 standard deviations
    middle = close.rolling(20).mean()
    spread = 2 * close.rolling(20).std()
    df["Upper"] = middle + spread
    df["Lower"] = middle - spread
    return df

def main():
    symbol = sys.argv[1] if len(sys.argv) > 1 else "INFY.NS"
    df = yf.Ticker(symbol).history(period="6mo")
    if df.empty:
        print("No data found. Check the symbol and your internet.")
        return
    last = add_indicators(df).iloc[-1]
    for name in ["Close", "EMA20", "RSI", "MACD", "Signal", "Upper", "Lower"]:
        print(f"{name:7}: {last[name]:.2f}")
    print("Trend  :", "above 20-day EMA" if last["Close"] > last["EMA20"] else "at or below 20-day EMA")

if __name__ == "__main__":
    main()
