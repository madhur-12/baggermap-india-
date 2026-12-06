import json
import datetime
import yfinance as yf

# Starter NSE tickers (add as many as you want here later)
TICKERS = [
    "SONACOMS.NS", "UNOMINDA.NS", "KPITTECH.NS", "EXIDEIND.NS", "GABRIEL.NS",
    "TATAMOTORS.NS", "APARINDS.NS", "CUMMINSIND.NS", "ABB.NS", "TECHNOE.NS",
    "CGPOWER.NS", "SYRMA.NS", "KAYNES.NS", "AVALON.NS", "AMBER.NS",
    "DIXON.NS", "BEL.NS", "SOLARINDS.NS", "TITAGARH.NS", "DATAPATTNS.NS"
]

results = {}

for symbol in TICKERS:
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        price = info.get("currentPrice") or info.get("regularMarketPrice")
        pe = info.get("trailingPE")
        de = info.get("debtToEquity")

        results[symbol.replace(".NS", "")] = {
            "price": round(price, 2) if price else None,
            "pe": round(pe, 2) if pe else None,
            "de": round(de / 100, 2) if de is not None else None
        }
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")

output = {
    "last_updated": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    "stocks": results
}

with open("data.json", "w") as f:
    json.dump(output, f, indent=2)

print("Successfully updated data.json")
