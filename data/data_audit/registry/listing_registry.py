"""Build a listing registry from data.binance.vision (public archive).

For each market (spot USDT pairs, USD-M futures) list every symbol in the
monthly aggTrades archive, then its first and last archived month.
Compare with the live exchangeInfo to flag delisted symbols.
Usage: python listing_registry.py OUTDIR
"""
import os
import urllib.error, csv, json, sys, re, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))


def get(url, tries=6):
    import time
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError:
            raise
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


def s3_list(prefix, delimiter=True):
    """Return (common_prefixes, keys) for a prefix, following pagination."""
    prefixes, keys, marker = [], [], ""
    while True:
        url = f"{S3}?prefix={urllib.parse.quote(prefix)}&marker={urllib.parse.quote(marker)}" + ("&delimiter=/" if delimiter else "")
        root = ET.fromstring(get(url))
        prefixes += [p.find(NS + "Prefix").text for p in root.findall(NS + "CommonPrefixes")]
        keys += [c.find(NS + "Key").text for c in root.findall(NS + "Contents")]
        if root.find(NS + "IsTruncated").text != "true":
            return prefixes, keys
        nm = root.find(NS + "NextMarker")
        marker = nm.text if nm is not None else keys[-1]


def months(prefix):
    _, keys = s3_list(prefix)
    ms = sorted(set(m.group(1) for k in keys if (m := re.search(r"(\d{4}-\d{2})\.zip$", k))))
    return ms


MARKETS = {
    "spot": "data/spot/monthly/aggTrades/",
    "um": "data/futures/um/monthly/aggTrades/",
}
LIVE = {
    "spot": "https://data-api.binance.vision/api/v3/exchangeInfo",
    "um": "https://fapi.binance.com/fapi/v1/exchangeInfo",
}

summary = {}
for mkt, pfx in MARKETS.items():
    if os.path.exists(f"{OUT}/registry_{mkt}.csv"):
        continue
    syms = [p[len(pfx):-1] for p in s3_list(pfx)[0]]
    if mkt == "spot":
        syms = [s for s in syms if s.endswith("USDT")]
    try:
        info = json.loads(get(LIVE[mkt]))["symbols"]
        live = {s["symbol"]: s for s in info}
        live_ok = True
    except Exception as e:  # geo-block etc.
        print(mkt, "exchangeInfo failed:", e)
        live, live_ok = {}, False

    def row(s):
        ms = months(f"{pfx}{s}/")
        L = live.get(s, {})
        return {
            "symbol": s,
            "first_month": ms[0] if ms else "",
            "last_month": ms[-1] if ms else "",
            "n_months": len(ms),
            "live_status": L.get("status", "ABSENT" if live_ok else "UNKNOWN"),
            "contract_type": L.get("contractType", ""),
            "onboard_ms": L.get("onboardDate", ""),
        }

    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(row, syms))
    with open(f"{OUT}/registry_{mkt}.csv", "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    summary[mkt] = len(rows)
    print(mkt, len(rows), "symbols")
print(summary)
