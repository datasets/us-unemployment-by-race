"""Build data/*.csv from archive/bls-*.json (BLS public data API, Current Population Survey).
    python3 scripts/build.py        (standard library only)

monthly.csv: unemployment rates by month, seasonally adjusted, and the Black rate divided by the White rate.
annual.csv: averages of the unadjusted monthly rates for each year that has a December figure.
employment.csv: share of people aged 16 and over with a job, by month, seasonally adjusted.

BLS marks a month it has no figure for with "-". October 2025 is the only one (no household survey
during the government shutdown) and is left blank. The build stops on any other blank or missing
month, if a series is absent or starts at a different date, if a month appears twice with different
values, if the overall rate falls outside the range of the White and Black rates, or if a year's
adjusted and unadjusted averages differ by more than 0.3 points.
"""
import csv, json, pathlib
from decimal import Decimal, ROUND_HALF_UP

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATES = {"total": ("LNS14000000", "1972-01"), "white": ("LNS14000003", "1972-01"), "black": ("LNS14000006", "1972-01"),
         "hispanic": ("LNS14000009", "1973-03"), "asian": ("LNS14032183", "2003-01")}
ADULTS = {"white_men": ("LNS14000028", "1972-01"), "white_women": ("LNS14000029", "1972-01"),
          "black_men": ("LNS14000031", "1972-01"), "black_women": ("LNS14000032", "1972-01")}
JOBS = {"total": ("LNS12300000", "1972-01"), "white": ("LNS12300003", "1972-01"), "black": ("LNS12300006", "1972-01"),
        "hispanic": ("LNS12300009", "1973-03"), "asian": ("LNS12332183", "2003-01")}
RAW = {"total": ("LNU04000000", "1972-01"), "white": ("LNU04000003", "1972-01"), "black": ("LNU04000006", "1972-01"),
       "hispanic": ("LNU04000009", "1973-03"), "asian": ("LNU04032183", "2000-01")}
NO_SURVEY = {"2025-10"}

series = {}
for path in sorted((ROOT / "archive").glob("bls-*.json")):
    answer = json.loads(path.read_text())
    if answer.get("status") != "REQUEST_SUCCEEDED":
        raise SystemExit(f"build: {path.name}: {answer.get('status')}")
    for s in answer["Results"]["series"]:
        seen = series.setdefault(s["seriesID"], {})
        for r in s["data"]:
            if not ("M01" <= r["period"] <= "M12"):
                raise SystemExit(f"build: {s['seriesID']}: unexpected period {r['period']}")
            month = f"{r['year']}-{r['period'][1:]}"
            if seen.setdefault(month, r["value"]) != r["value"]:
                raise SystemExit(f"build: {s['seriesID']} {month}: two values")

last = max(series[RATES["total"][0]])
MONTHS = [f"{y}-{m:02d}" for y in range(1972, int(last[:4]) + 1) for m in range(1, 13) if f"{y}-{m:02d}" <= last]


def load(columns):
    out = {}
    for name, (code, start) in columns.items():
        raw, want = series.get(code, {}), [m for m in MONTHS if m >= start]
        if sorted(raw) != want:
            raise SystemExit(f"build: {code} ({name}): months differ from {start} to {last}: {sorted(set(want) ^ set(raw))[:12]}")
        blank = {m for m, v in raw.items() if v == "-"}
        if blank != {m for m in NO_SURVEY if m >= start}:
            raise SystemExit(f"build: {code} ({name}): blank months are {sorted(blank)}, expected {sorted(NO_SURVEY)}")
        out[name] = {m: Decimal(v) for m, v in raw.items() if v != "-"}
        if not all(0 < v < 100 for v in out[name].values()):
            raise SystemExit(f"build: {code} ({name}): value outside 0 to 100")
    return out


def rounded(x, places):
    return x.quantize(Decimal(places), ROUND_HALF_UP)


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows, {rows[0][0]} to {rows[-1][0]}")


rates, adults, jobs, raw = load(RATES), load(ADULTS), load(JOBS), load(RAW)
for m, v in rates["total"].items():
    if not rates["white"][m] <= v <= rates["black"][m]:
        raise SystemExit(f"build: {m}: overall rate {v} outside White {rates['white'][m]} to Black {rates['black'][m]}")

write("monthly.csv", ["month", *RATES, "black_to_white_ratio", *(k + "_20_and_over" for k in ADULTS)],
      [[m, *(rates[k].get(m, "") for k in RATES),
        rounded(rates["black"][m] / rates["white"][m], "0.01") if m in rates["black"] else "",
        *(adults[k].get(m, "") for k in ADULTS)] for m in MONTHS])
write("employment.csv", ["month", *JOBS], [[m, *(jobs[k].get(m, "") for k in JOBS)] for m in MONTHS])

rows = []
for y in sorted({m[:4] for m in MONTHS if m.endswith("-12")}):
    mean = {}
    for k in RAW:
        v = [x for m, x in raw[k].items() if m[:4] == y]
        if len(v) >= 11:  # Hispanic 1973 has ten months, so it stays blank; 2025 has eleven
            mean[k] = sum(v) / len(v)
        a = [x for m, x in rates[k].items() if m[:4] == y]
        if k in mean and len(a) == len(v) and abs(sum(a) / len(a) - mean[k]) > Decimal("0.3"):
            raise SystemExit(f"build: {y} {k}: adjusted and unadjusted averages differ")
    rows.append([y, *(rounded(mean[k], "0.1") if k in mean else "" for k in RAW), rounded(mean["black"] / mean["white"], "0.01")])
write("annual.csv", ["year", *RAW, "black_to_white_ratio"], rows)
