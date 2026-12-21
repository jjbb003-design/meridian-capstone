"""Convert Firecrawl's saved HTML into a CSV without requesting the page again."""
import csv
from pathlib import Path

from bs4 import BeautifulSoup

DATA = Path(__file__).resolve().parents[1] / "data"


def main():
    html = (DATA / "largest_companies_firecrawl.html").read_text(encoding="utf-8")
    table = BeautifulSoup(html, "html.parser").select_one("table.wikitable")
    if table is None:
        raise ValueError("The scrape contains no company table.")
    for hidden in table.select('[style*="display:none"], [style*="display: none"]'):
        hidden.decompose()
    for br in table.find_all("br"):
        br.replace_with(" ")
    rows = [
        [" ".join(cell.get_text().split()) for cell in row.find_all(["th", "td"])]
        for row in table.find_all("tr")
    ]
    if len(rows) != 101 or any(len(row) != 7 for row in rows):
        raise ValueError("Expected the seven-column table of 100 public companies.")
    if [row[0] for row in rows[1:]] != [str(n) for n in range(1, 101)]:
        raise ValueError("Check the ranks in the saved table.")
    with (DATA / "largest_companies.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print(f"Saved {len(rows) - 1} companies.")


if __name__ == "__main__":
    main()
