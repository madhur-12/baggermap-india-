import csv
import io
import json
import datetime
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
import yfinance as yf

# 1. Your 40 Curated Picks & Shovels Tickers (for Tab 1)
CURATED_TICKERS = [
    "TATAMOTORS.NS", "OLAELEC.NS", "SONACOMS.NS", "UNOMINDA.NS", "KPITTECH.NS",
    "EXIDEIND.NS", "GABRIEL.NS", "MOTHERSON.NS", "ENDURANCE.NS", "BHARATFORG.NS",
    "ARE&M.NS", "TATAPOWER.NS", "NTPC.NS", "APARINDS.NS", "CUMMINSIND.NS",
    "ABB.NS", "TECHNOE.NS", "CGPOWER.NS", "SIEMENS.NS", "POLYCAB.NS",
    "KEI.NS", "TRITURBINE.NS", "DIXON.NS", "KAYNES.NS", "SYRMA.NS",
    "AVALON.NS", "AMBER.NS", "PGEL.NS", "CYIENTDLM.NS", "NETWEB.NS",
    "HAL.NS", "RVNL.NS", "BEL.NS", "SOLARINDS.NS", "TITAGARH.NS",
    "DATAPATTNS.NS", "MAZDOCK.NS", "MTARTECH.NS", "PARAS.NS", "JWL.NS"
]

def fetch_stock(symbol, name=None, industry=None):
    try:
        info = yf.Ticker(symbol).info
        price = info.get("currentPrice") or info.get("regularMarketPrice")
        pe = info.get("trailingPE")
        de = info.get("debtToEquity")
        growth = info.get("earningsGrowth")
        margin = info.get("operatingMargins")
        inst = info.get("heldPercentInstitutions")

        return symbol.replace(".NS", ""), {
            "name": name or info.get("shortName") or symbol.replace(".NS", ""),
            "sector": industry or info.get("sector") or "Other",
            "price": round(price, 2) if price else None,
            "pe": round(pe, 2) if pe else None,
            "de": round(de / 100, 2) if de is not None else None,
            "epsGrowth": round(growth * 100, 1) if growth is not None else None,
            "opMargin": round(margin * 100, 1) if margin is not None else None,
            "inst": round(inst * 100) if inst is not None else None
        }
    except Exception:
        return symbol.replace(".NS", ""), None

# --- PART A: Update Curated 40 (data.json) ---
curated_results = {}
with ThreadPoolExecutor(max_workers=8) as executor:
    futures = [executor.submit(fetch_stock, sym) for sym in CURATED_TICKERS]
    for f in as_completed(futures):
        ticker, data = f.result()
        if data:
            curated_results[ticker] = {
                "price": data["price"],
                "pe": data["pe"],
                "de": data["de"]
            }

now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
with open("data.json", "w") as f:
    json.dump({"last_updated": now_str, "stocks": curated_results}, f, indent=2)
print(f"Updated data.json with {len(curated_results)} curated stocks.")

# --- PART B: Download Official Nifty 500 List & Fetch Data (nifty500.json) ---
nifty_url = "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"
req = urllib.request.Request(nifty_url, headers={"User-Agent": "Mozilla/5.0"})
nifty_list = []

try:
    with urllib.request.urlopen(req, timeout=20) as resp:
        lines = resp.read().decode("utf-8").splitlines()
        reader = csv.DictReader(lines)
        for row in reader:
            sym = row.get("Symbol", "").strip()
            if sym:
                nifty_list.append((
                    f"{sym}.NS",
                    row.get("Company Name", "").strip(),
                    row.get("Industry", "Other").strip()
                ))
    print(f"Downloaded {len(nifty_list)} tickers from NSE Nifty 500 CSV.")
except Exception as e:
    print(f"Could not download Nifty 500 CSV: {e}")

nifty_results = []
if nifty_list:
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(fetch_stock, s, n, ind) for s, n, ind in nifty_list]
        for f in as_completed(futures):
            ticker, data = f.result()
            if data and data["price"]:
                data["ticker"] = ticker
                nifty_results.append(data)

    nifty_results.sort(key=lambda x: x["ticker"])
    with open("nifty500.json", "w") as f:
        json.dump({"last_updated": now_str, "stocks": nifty_results}, f)
    print(f"Updated nifty500.json with {len(nifty_results)} stocks.")
