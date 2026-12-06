import json
import datetime
import yfinance as yf

TICKERS = [
    # --- EV & Mobility (11) ---
    "TATAMOTORS.NS", "OLAELEC.NS", "SONACOMS.NS", "UNOMINDA.NS", "KPITTECH.NS",
    "EXIDEIND.NS", "GABRIEL.NS", "MOTHERSON.NS", "ENDURANCE.NS", "BHARATFORG.NS",
    "ARE&M.NS",

    # --- Power Grid & Data Centers (11) ---
    "TATAPOWER.NS", "NTPC.NS", "APARINDS.NS", "CUMMINSIND.NS", "ABB.NS",
    "TECHNOE.NS", "CGPOWER.NS", "SIEMENS.NS", "POLYCAB.NS", "KEI.NS",
    "TRITURBINE.NS",

    # --- Electronics (EMS) & Semis (8) ---
    "DIXON.NS", "KAYNES.NS", "SYRMA.NS", "AVALON.NS", "AMBER.NS",
    "PGEL.NS", "CYIENTDLM.NS", "NETWEB.NS",

    # --- Defense & Railways (10) ---
    "HAL.NS", "RVNL.NS", "BEL.NS", "SOLARINDS.NS", "TITAGARH.NS",
    "DATAPATTNS.NS", "MAZDOCK.NS", "MTARTECH.NS", "PARAS.NS", "JWL.NS"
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
    "last_updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "stocks": results
}

with open("data.json", "w") as f:
    json.dump(output, f, indent=2)

print(f"Successfully updated data.json with {len(results)} stocks")
