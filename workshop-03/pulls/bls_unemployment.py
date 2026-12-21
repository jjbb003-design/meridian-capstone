"""Download the unadjusted Los Angeles County unemployment rate from BLS v1."""
import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen

SERIES = "LAUCN060370000000003"
URL = f"https://api.bls.gov/publicAPI/v1/timeseries/data/{SERIES}"
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "bls_unemployment.csv"


def main():
    print(f"GET {URL}")
    request = Request(URL, headers={"User-Agent": "Workshop03 public data pull/1.0"})
    with urlopen(request, timeout=40) as response:
        result = json.load(response)
    if result["status"] != "REQUEST_SUCCEEDED":
        raise RuntimeError(result.get("message", "BLS request failed"))
    series, = result["Results"]["series"]
    if series["seriesID"] != SERIES or not series["data"]:
        raise ValueError("BLS returned an unexpected series or no observations.")

    # Keep the published order, annual averages, missing markers and footnotes.
    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["series_id", "year", "period", "period_name", "value", "footnotes"])
        for row in series["data"]:
            notes = " | ".join(
                f"{n.get('code', '')} {n['text']}".strip()
                for n in row.get("footnotes", []) if n.get("text")
            )
            writer.writerow([SERIES, row["year"], row["period"], row["periodName"],
                             row["value"], notes])
    print(f"Saved {len(series['data'])} observations to {OUTPUT.name}.")


if __name__ == "__main__":
    main()
