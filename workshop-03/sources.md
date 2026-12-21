# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: the latest available American Community Survey five-year estimates, covering 2020–2024
- the fields: county name, total population and median household income
- the places: all 58 California counties
- who is asking: the person registered for the Census API key

Section 3, the USAFacts connector. You expect the request to name:

- the source: the U.S. Bureau of Labor Statistics (BLS)
- the places: California and the United States for the workshop comparison
- the years: 2024, 2025 and 2026, covering the 24 months from December 2024 through November 2026

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two
   values?

## Source notes

### 2. Los Angeles County unemployment rate

1. Which method did the pull use?

   Bureau of Labor Statistics Public Data API v1 from Python. No Census key was configured, so this is the permitted no-key fallback.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   U.S. Bureau of Labor Statistics, Local Area Unemployment Statistics. [Los Angeles County, California, series LAUCN060370000000003](https://data.bls.gov/timeseries/LAUCN060370000000003), unemployment rate in percent, not seasonally adjusted. Retrieved December 20, 2026 in Los Angeles (December 21 UTC).

   Send this plain GET with no parameters, body or key.

   ```text
   GET https://api.bls.gov/publicAPI/v1/timeseries/data/LAUCN060370000000003
   ```

   The [v1 single-series request](https://www.bls.gov/developers/api_signature.htm) returns a rolling three-year window. This pull covers 2024 through November 2026. Run `python workshop-03/pulls/bls_unemployment.py` from the repository root with the virtual environment active. The file is `data/bls_unemployment.csv`.

3. Why did this method fit this data?

   Once I know which unemployment series I want, Python makes it easy to automate the download. I can run the same script again when I need an update.

4. Did the rows pass through your agent on the way to the file?

   No. The script downloaded the observations from BLS and saved them directly to the CSV. It printed the request address and the number of records. The agent reviewed selected rows afterward.

5. What did you compare to check the data, and what were the two
   values?

   For May 2026, the CSV showed **5.2%** unemployment in Los Angeles County and the [BLS county table](https://data.bls.gov/timeseries/LAUCN060370000000003) showed **5.2%**, both unadjusted. I’d use Power Query to separate the M13 annual averages (5.8% in 2024 and 5.7% in 2025) from the months before charting them. October 2025 has a dash because the federal shutdown interrupted data collection. BLS based its 2025 average on 11 months. I’d flag the gap and leave it visible until I could decide whether an estimate would be useful.

### 3. Monthly unemployment in California and the United States

1. Which method did the pull use?

   USAFacts MCP connector, using its BLS source.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   U.S. Bureau of Labor Statistics, [public series tables](https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026). Retrieved December 20, 2026 in Los Angeles (December 21 UTC). Both unemployment rates are seasonally adjusted percentages. Use the latest 24 monthly periods in the response, December 2024 through November 2026 inclusive. Keep the original missing markers. Output is `data/usafacts_unemployment.csv`.

   Connector at <https://data.mcp.usafacts.org/mcp>. The calls below are in execution order. Each line gives the tool and its exact arguments.

   ```jsonl
   {"tool":"list_sources","arguments":{}}
   {"tool":"get_source","arguments":{"source_id":"bls"}}
   {"tool":"get_source_tools","arguments":{"source_id":"bls","tools":["searchSeries","getSeriesData"]}}
   {"tool":"call_source_tool","arguments":{"source_id":"bls","tool_name":"searchSeries","arguments":{"query":"California unemployment rate","survey":"la","limit":5}}}
   {"tool":"call_source_tool","arguments":{"source_id":"bls","tool_name":"getSeriesData","arguments":{"seriesid":["LASST060000000000003","LNS14000000"],"startyear":"2024","endyear":"2026","catalog":true,"annualaverage":false}}}
   ```

   Series lookup citation as returned

   ```json
   {
     "title": "Search BLS series by title and the dimension codes series IDs are built from.",
     "access_url": "https://download.bls.gov/pub/time.series/",
     "public_url": "https://www.bls.gov/data/",
     "resource_name": "Series matching \"California unemployment rate\"",
     "date_published": null,
     "date_ingested": "2026-12-02",
     "author": "Bureau of Labor Statistics (BLS)",
     "publisher": "U.S. Bureau of Labor Statistics",
     "date_accessed": "2026-12-21",
     "source_type": "hosted_api",
     "disclaimer": "This product uses the Bureau of Labor Statistics (BLS) Data API but is not endorsed or certified by BLS. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.",
     "tos_url": "https://www.bls.gov/developers/termsOfService.htm"
   }
   ```

   Data citation as returned

   ```json
   {
     "title": "Fetch observations for up to 50 BLS series.",
     "access_url": "https://api.bls.gov/publicAPI/v2/timeseries/data/",
     "public_url": "https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026",
     "resource_name": "BLS series LASST060000000000003, LNS14000000",
     "date_published": null,
     "date_ingested": null,
     "author": "Bureau of Labor Statistics (BLS)",
     "publisher": "U.S. Bureau of Labor Statistics",
     "date_accessed": "2026-12-21",
     "source_type": "api",
     "disclaimer": "This product uses the Bureau of Labor Statistics (BLS) Data API but is not endorsed or certified by BLS. BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.",
     "tos_url": "https://www.bls.gov/developers/termsOfService.htm"
   }
   ```

3. Why did this method fit this data?

   USAFacts gave me one place to look across several government data sources. I could find who produced the unemployment rates and get both series from BLS.

4. Did the rows pass through your agent on the way to the file?

   Yes. The agent saw the monthly values for California and the United States before saving the connector response to the CSV.

5. What did you compare to check the data, and what were the two
   values?

   I wanted to check the whole California column because a few good rows could hide a bad one. All 24 monthly entries matched the [BLS tables](https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LASST060000000000003&series_id=LNS14000000&years_option=specific_years&from_year=2024&to_year=2026). For May 2026, the CSV showed **5.3%** for California and BLS showed **5.3%**. Both series had a dash for October 2025. BLS attributed the missing observations to the lapse in federal funding.

### 4. Largest public U.S. companies by revenue

1. Which method did the pull use?

   Firecrawl MCP scrape followed by a local Python conversion.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   [Wikipedia contributors, List of largest companies in the United States by revenue](https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue). Retrieved December 20, 2026 in Los Angeles (December 21 UTC). The first table is the public-company ranking based on the 2025 Fortune 500, mostly fiscal 2024. Revenue is in millions of U.S. dollars.

   Firecrawl MCP at <https://mcp.firecrawl.dev/v2/mcp-oauth>. The two balance checks bracketed the scrape. Its `metadata.creditsUsed` was 1.

   ```jsonl
   {"tool":"firecrawl_credit_usage","arguments":{"view":"current"}}
   {"tool":"firecrawl_scrape","arguments":{"url":"https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue","formats":["html"],"includeTags":["table.wikitable"],"onlyMainContent":false,"maxAge":0,"objective":"Preserve the first public company ranking table and verify its revenue figures."}}
   {"tool":"firecrawl_credit_usage","arguments":{"view":"current"}}
   ```

   Save the returned `html` field unchanged as `data/largest_companies_firecrawl.html`. From the repository root, run `python workshop-03/pulls/largest_companies.py` with the packages in `workshop-03/requirements.txt`. This writes the first table's visible cell text to `data/largest_companies.csv`, preserving punctuation and signs and removing formatting, decorative icons and hidden sorting markup. The source snapshot and its CSV adaptation are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Article history and credits](https://en.wikipedia.org/w/index.php?title=List_of_largest_companies_in_the_United_States_by_revenue&action=history).

3. Why did this method fit this data?

   I only needed the first table on one Wikipedia page. The standard API and download options give me page markup. With Firecrawl I could target the tables, save the HTML once and use Python to convert the one I wanted to CSV.

4. Did the rows pass through your agent on the way to the file?

   The agent saw the page and a preview of the HTML that Firecrawl returned. A Python script converted the first table in the saved HTML to CSV without retyping the rows.

5. What did you compare to check the data, and what were the two
   values?

   All 700 cells across 100 companies and seven columns matched Wikipedia, including the full revenue column. For an independent check, I used Alphabet’s annual report. The CSV listed **$350,018 million** in revenue. Alphabet’s [Form 10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) reported **$350,018 million** in consolidated revenue for the year ended December 31, 2024. I used the 2024 column in the 2025 filing to match the year behind the ranking.

## A source I checked

Where in Los Angeles should In-N-Out open its next restaurant? I’d start with the [LAPD NIBRS Offenses Dataset](https://catalog.data.gov/dataset/lapd-nibrs-offenses-dataset-2026-to-present), published by the City of Los Angeles in CSV and JSON. I chose it because I’m looking at sites within the city and can map reported robberies by block. I’d compare those patterns with household income and population density using [Census data](https://www.census.gov/data/developers/data-sets/acs-5year.html). The biggest limitation for me is that the records only cover crimes people report.

## Which method first

I’d download the LAPD NIBRS Offenses CSV from the City of Los Angeles and open it in Power Query first. That lets me check a whole column at once before I start mapping robberies around possible In-N-Out locations. I’d have Codex scan the public data for discrepancies, then go over the flagged records with me. Before cleaning anything, I’d pick a random sample and check the dates, locations and offense types against the city’s original records. If a value is missing, I’d want to know why and whether it’s worth fixing. That’s what stood out to me about data integrity in this workshop. The missing October unemployment rate showed me that a gap can come from how the data was collected. I’d keep customer records out of Codex and GitHub, including names, email addresses and home addresses. I don’t need anyone’s personal information to compare neighborhoods.

no key used
