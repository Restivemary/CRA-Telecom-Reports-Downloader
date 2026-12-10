"""Download the statistical quarterly reports from asnad.cra.ir.

Selenium is used to page through the document grid; each report's detail page
is then fetched with ``requests`` and the Excel file it links to is saved
into the ``files/`` directory.
"""

import os
import re
import time

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://asnad.cra.ir"
DOCUMENTS_URL = (
    f"{BASE_URL}/fa/Public/Documents"
    "?parentId=d5bbe58c-3b65-e511-80a1-ac72896a451d"
)
OUTPUT_DIR = "files"
FILENAME_PREFIX = "فصلنامه آماری جلد "  # "Statistical Quarterly, Volume "

# Volume numbers (written out in Persian) with special handling.
VOLUME_37 = "سی و هفت"  # "thirty-seven": with `only_recent`, stop at this volume
VOLUME_45 = "چهل و پنج"  # "forty-five": its page lists the file link first, not last

# Captures (volume name, detail-page link) from the grid's HTML.
REPORT_PATTERN = re.compile(
    r'آماری\s+جلد\s+([^<]+).*?<a\s+href="([^"]+)"',
    re.DOTALL,
)
# Matches the "download" (دانلود) link on a report's detail page.
DOWNLOAD_LINK_PATTERN = re.compile(r'<a.*?href="(.*?)".*?>دانلود</a>')

NEXT_ICON_SELECTOR = "#DocumentFolderGrid .k-i-arrow-60-right"
NEXT_PAGE_BUTTON_XPATH = '//*[@id="DocumentFolderGrid"]/div/a[3]/span'
DOCUMENTS_LIST_ID = "documentsList"


class ReportFetcher:
    """Scrapes the report list page by page and downloads each report.

    Args:
        wait_for_documents_list: Seconds to wait for the documents list to appear.
        wait_for_page_load: Seconds to sleep after each page turn before scraping.
        wait_for_initial_page_load: Page-load timeout (seconds) for the first page.
        wait_for_next_button: Seconds to wait for the pager arrow to be clickable.
        wait_for_next_page_click: Seconds to wait for the "next page" button
            to become clickable before clicking it.
        num_pages: Number of grid pages to scrape.
        only_recent: If True, stop at volume 37 (older volumes are skipped) and
            scrape two fewer pages, since those pages hold only older volumes.
    """

    def __init__(
        self,
        wait_for_documents_list=20,
        wait_for_page_load=15,
        wait_for_initial_page_load=40,
        wait_for_next_button=20,
        wait_for_next_page_click=220,
        num_pages=4,
        only_recent=True,
    ):
        self.wait_for_documents_list = wait_for_documents_list
        self.wait_for_page_load = wait_for_page_load
        self.wait_for_initial_page_load = wait_for_initial_page_load
        self.wait_for_next_button = wait_for_next_button
        self.wait_for_next_page_click = wait_for_next_page_click
        self.only_recent = only_recent
        self.num_pages = num_pages - 2 if only_recent else num_pages

    def download_reports(self, matches):
        """Download the spreadsheet for every (volume, detail link) match."""
        os.makedirs(OUTPUT_DIR, exist_ok=True)

        for volume, detail_link in matches:
            if VOLUME_37 in volume and self.only_recent:
                break

            detail_page = requests.get(BASE_URL + detail_link).text
            download_links = DOWNLOAD_LINK_PATTERN.findall(detail_page)
            index = 0 if VOLUME_45 in volume else -1
            file_url = BASE_URL + "/" + download_links[index]

            response = requests.get(file_url)
            path = os.path.join(OUTPUT_DIR, f"{FILENAME_PREFIX}{volume.strip()}.xlsx")
            with open(path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

    def process_page(self, html):
        """Extract report links from one page of HTML and download them."""
        normalized_html = str(BeautifulSoup(html, "html.parser"))
        self.download_reports(REPORT_PATTERN.findall(normalized_html))

    def fetch_all(self):
        """Walk through all grid pages and download every report found."""
        driver = webdriver.Chrome()
        try:
            driver.get(DOCUMENTS_URL)
            driver.set_page_load_timeout(self.wait_for_initial_page_load)

            for page in range(self.num_pages):
                time.sleep(self.wait_for_page_load)

                WebDriverWait(driver, self.wait_for_documents_list).until(
                    EC.presence_of_element_located((By.ID, DOCUMENTS_LIST_ID))
                )
                self.process_page(driver.page_source)

                WebDriverWait(driver, self.wait_for_next_button).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, NEXT_ICON_SELECTOR))
                )
                next_icon = driver.find_element(By.CSS_SELECTOR, NEXT_ICON_SELECTOR)

                if page == 0:
                    driver.execute_script(
                        "window.scrollTo(0, document.body.scrollHeight);"
                    )

                ActionChains(driver).move_to_element(next_icon).perform()

                is_last_page = page == self.num_pages - 1
                if not is_last_page:
                    WebDriverWait(driver, self.wait_for_next_page_click).until(
                        EC.element_to_be_clickable((By.XPATH, NEXT_PAGE_BUTTON_XPATH))
                    )
                    driver.find_element(By.XPATH, NEXT_PAGE_BUTTON_XPATH).click()
        finally:
            driver.quit()


def main():
    try:
        ReportFetcher(wait_for_initial_page_load=120).fetch_all()
        print("Finished fetching files successfully.")
    except Exception as error:
        print(
            "Error occurred! Check your internet connection or adjust the "
            f"waiting parameters.\nDetails: {error!r}"
        )


if __name__ == "__main__":
    main()