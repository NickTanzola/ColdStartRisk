import csv, re, sys, os, collections as C
d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
sp = list(csv.DictReader(open(f"{d}/registry_spot.csv", encoding="utf8")))
um = list(csv.DictReader(open(f"{d}/registry_um.csv", encoding="utf8")))
for name, rows in [("spot", sp), ("um", um)]:
    fm = [r["first_month"] for r in rows if r["first_month"]]
    lm = [r["last_month"] for r in rows if r["last_month"]]
    print(name, "first-month range", min(fm), max(fm), "| last-month max", max(lm),
          "| empty", sum(1 for r in rows if not r["first_month"]))
    print("  live_status:", C.Counter(r["live_status"] for r in rows))
    gaps = [r for r in rows if r["n_months"] and int(r["n_months"]) > 0]
# filters
LEV = re.compile(r"(UP|DOWN|BULL|BEAR)USDT$")
STABLE = {"USDCUSDT","BUSDUSDT","TUSDUSDT","FDUSDUSDT","USDPUSDT","PAXUSDT","USDSUSDT","USDSBUSDT","DAIUSDT","EURUSDT","GBPUSDT","AUDUSDT","EURIUSDT","AEURUSDT","USD1USDT","XUSDUSDT","BFUSDUSDT","USDEUSDT","RLUSDUSDT","SUSDUSDT","USTUSDT","USTCUSDT","TRYUSDT"}
spc = [r for r in sp if r["first_month"] and not LEV.search(r["symbol"]) and r["symbol"] not in STABLE]
perp = [r for r in um if r["first_month"] and "_" not in r["symbol"] and r["symbol"].endswith("USDT")]
print("\nclean spot USDT:", len(spc), " | USDT perps:", len(perp))
latest = max(r["last_month"] for r in sp + um)
def tab(rows, label):
    by = C.defaultdict(lambda: [0, 0])
    for r in rows:
        y = r["first_month"][:4]
        by[y][0] += 1
        by[y][1] += r["last_month"] < latest
    print(f"\n{label}: listings by first archived month's year (n, of which stopped before {latest})")
    for y in sorted(by): print(" ", y, by[y][0], by[y][1])
tab(spc, "SPOT USDT (clean)")
tab(perp, "USDT PERPS")
# left-censoring: symbols already present in first archive month
for name, rows in [("spot", spc), ("perp", perp)]:
    m0 = min(r["first_month"] for r in rows)
    print(name, "left-censored (present in first archive month", m0, "):", sum(r["first_month"] == m0 for r in rows))
# cross-listing proxy: perp whose base already had a Binance spot USDT pair earlier
spot_first = {}
for r in spc:
    spot_first[r["symbol"]] = r["first_month"]
def base(s):
    s = s[:-4]
    return re.sub(r"^(1000000|100000|10000|1000|1M)", "", s)
spot_by_base = {base(k): v for k, v in spot_first.items()}
cats = C.Counter()
for r in perp:
    b = base(r["symbol"]); sf = spot_by_base.get(b)
    if sf is None: cats["perp, never Binance spot (USDT)"] += 1
    elif sf < r["first_month"]: cats["perp after spot"] += 1
    elif sf == r["first_month"]: cats["perp same month as spot"] += 1
    else: cats["perp before spot"] += 1
print("\nperp vs spot ordering:", dict(cats))
# post-2021 genuinely new (not left-censored), by quarter-ish
new_perp = [r for r in perp if r["first_month"] >= "2021-01"]
new_spot = [r for r in spc if r["first_month"] >= "2021-01"]
print("\nperps first seen 2021+:", len(new_perp), " spot first seen 2021+:", len(new_spot))
# union of distinct bases newly appearing on Binance (either market) 2021+
first_any = {}
for r in spc + perp:
    b = base(r["symbol"]); first_any[b] = min(first_any.get(b, "9999"), r["first_month"])
fa = C.Counter(v[:4] for v in first_any.values())
print("distinct assets by year of FIRST appearance on Binance (spot or perp):", dict(sorted(fa.items())))
