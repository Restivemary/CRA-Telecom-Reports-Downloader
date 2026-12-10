# CRA Statistical Reports Fetcher

A small Python scraper that downloads the statistical quarterly reports (*فصلنامه آماری*) published on [asnad.cra.ir](https://asnad.cra.ir). It uses Selenium to page through the site's document grid, then downloads the Excel file linked from each report's detail page.

## How it works

1. Opens the documents page in Chrome and waits for the grid to load.
2. Extracts each report's volume name and detail-page link from the page HTML.
3. Fetches each detail page, finds the download link, and saves the file as `files/فصلنامه آماری جلد <volume>.xlsx`.
4. Clicks "next page" in the grid and repeats.

## Requirements

- Python 3.8+
- Google Chrome (recent version; Selenium 4.6+ downloads a matching driver automatically)
- Python packages:

```bash
pip install selenium requests beautifulsoup4
```

## Usage

```bash
python fetch_reports.py
```

Downloaded files are saved to a `files/` directory, which is created if it doesn't exist.

The site can be slow, so the script uses long waits by design. A full run with default settings takes several minutes.

### Using it from your own code

```python
from fetch_reports import ReportFetcher

fetcher = ReportFetcher(
    wait_for_initial_page_load=120,
    num_pages=4,
    only_recent=True,
)
fetcher.fetch_all()
```

## Configuration

All parameters are optional and passed to `ReportFetcher(...)`:

| Parameter | Default | Description |
|---|---|---|
| `wait_for_documents_list` | `20` | Seconds to wait for the documents list to appear. |
| `wait_for_page_load` | `15` | Seconds to sleep after each page turn before scraping. |
| `wait_for_initial_page_load` | `40` | Page-load timeout (seconds) for the first page. |
| `wait_for_next_button` | `20` | Seconds to wait for the pager arrow to become clickable. |
| `wait_for_next_page_click` | `220` | Seconds to wait for the "next page" button to become clickable. |
| `num_pages` | `4` | Number of grid pages to scrape. |
| `only_recent` | `True` | Stop at volume 37 (older volumes are skipped) and scrape two fewer pages, since those pages only contain older volumes that are not excel files. |

If you hit timeouts, increase the `wait_*` values, especially on a slow connection.

## Troubleshooting

- **"Error occurred!" message:** check your internet connection and raise the wait parameters. The exception details are printed below the message.
- **Chrome/driver errors:** make sure Chrome is installed and up to date, and that Selenium is version 4.6 or newer.
- **Nothing downloaded or wrong files:** the scraper depends on the site's current HTML structure (element IDs, CSS selectors, link patterns). If the site changes its layout, the selectors and regular expressions at the top of `fetch_reports.py` will need updating.

## Notes

- Please be considerate of the site's servers: avoid lowering the wait times aggressively or running the script repeatedly.
- Downloaded reports are the property of their publisher. Check the site's terms of use before redistributing them.
- This project is not affiliated with asnad.cra.ir.
