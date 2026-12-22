"""Download US unemployment and employment rates by race and ethnicity from the BLS public data API into archive/.
    python3 scripts/fetch.py        (standard library only, no key)

Without a key the API allows 25 requests a day and ten years a request, so the history is kept as
one file per ten years: archive/bls-1972-1981.json and so on, each exactly as returned. A file is
asked for again only when it reaches into the last five years, which is how far back BLS revises its
seasonal adjustment each January; older files are kept. That is one or two requests a refresh.
archive/sources.json records the request, bytes, sha256 and date of every file.
"""
import datetime, hashlib, json, pathlib, sys, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"
FIRST = 1972
SERIES = [
    # unemployment rate, seasonally adjusted: all, White, Black, Hispanic, Asian
    "LNS14000000", "LNS14000003", "LNS14000006", "LNS14000009", "LNS14032183",
    # the same, aged 20 and over: White men, White women, Black men, Black women
    "LNS14000028", "LNS14000029", "LNS14000031", "LNS14000032",
    # share of people aged 16 and over with a job, seasonally adjusted: all, White, Black, Hispanic, Asian
    "LNS12300000", "LNS12300003", "LNS12300006", "LNS12300009", "LNS12332183",
    # unemployment rate, not seasonally adjusted: all, White, Black, Hispanic, Asian
    "LNU04000000", "LNU04000003", "LNU04000006", "LNU04000009", "LNU04032183",
]

today = datetime.date.today()
ARCHIVE.mkdir(exist_ok=True)
index = ARCHIVE / "sources.json"
known = {f["name"]: f for f in json.loads(index.read_text())["files"]} if index.exists() else {}

for start in range(FIRST, today.year + 1, 10):
    name = f"bls-{start}-{start + 9}.json"
    path = ARCHIVE / name
    if path.exists() and name in known and start + 9 < today.year - 5:
        continue
    if path.exists() and known.get(name, {}).get("retrieved") == today.isoformat():
        print(f"{name}: already fetched today")
        continue
    request = {"seriesid": SERIES, "startyear": str(start), "endyear": str(min(start + 9, today.year))}
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    URL, data=json.dumps(request).encode(),
                    headers={"User-Agent": UA, "Content-Type": "application/json"}), timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 3:
                sys.exit(f"fetch: {name}: {e}")
            time.sleep(10 * attempt)
    answer = json.loads(body)
    got = [s["seriesID"] for s in answer.get("Results", {}).get("series", []) if s["data"]]
    if answer.get("status") != "REQUEST_SUCCEEDED" or not got:  # for example the daily limit: keep the old file
        sys.exit(f"fetch: {name}: {answer.get('status')} {answer.get('message')}")
    path.write_bytes(body)
    known[name] = {"name": name, "url": URL, "post": request, "bytes": len(body),
                   "sha256": hashlib.sha256(body).hexdigest(), "retrieved": today.isoformat()}
    index.write_text(json.dumps({"userAgent": UA, "files": [known[k] for k in sorted(known)]}, indent=2) + "\n")
    print(f"{name}: {len(body)} bytes, {len(got)} series; {answer.get('message')}")
    time.sleep(2)
