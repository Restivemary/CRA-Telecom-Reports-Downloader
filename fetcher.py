import time, re, requests
from selenium.webdriver import ActionChains
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup


class fetch_reports:
    
    def __init__(self, wait_for_nex_page_button=20, wait_before_click=110, wait_for_page_load=15, wait_for_initial_page_load=40, num_pages=4, only_csv=True):
        self.wait_for_nex_page_button = wait_for_nex_page_button
        self.wait_before_click = wait_before_click
        self.wait_for_page_load = wait_for_page_load
        self.wait_for_initial_page_load = wait_for_initial_page_load
        self.only_csv = only_csv
        self.num_pages = num_pages-2 if only_csv else num_pages
        self.files = []
        self.URL = "https://asnad.cra.ir/fa/Public/Documents?parentId=d5bbe58c-3b65-e511-80a1-ac72896a451d"

    def get_csv_link(self, matches):

        for match in matches:

            if match[0].__contains__('سی و هفت') and self.only_csv:
                break

            page = requests.get('https://asnad.cra.ir'+ match[1]).text

            links = re.findall(r'<a.*?href="(.*?)".*?>دانلود</a>', str(page))
            link = 'https://asnad.cra.ir/' + links[0 if match[0].__contains__('چهل و پنج') else -1]
            file = requests.get(link)

            with open("files/" + "فصلنامه آماری جلد " + match[0].strip() + '.xlsx', 'wb') as f:
                for chunk in file.iter_content(chunk_size=8192):
                    f.write(chunk)

    def get_reports(self, html):

        soup = BeautifulSoup(html, "html.parser")   

        pattern = re.compile(
        r'آماری\s+جلد\s+([^<]+).*?<a\s+href="([^"]+)"',
        re.DOTALL
        )

        matches = pattern.findall(str(soup))
        self.get_csv_link(matches)

    def fetch_all(self):

        driver = webdriver.Chrome()
        driver.get(self.URL)
        driver.set_page_load_timeout(self.wait_for_initial_page_load)

        for page in range(self.num_pages):

            time.sleep(self.wait_for_page_load)   

            WebDriverWait(driver, self.wait_for_nex_page_button).until(EC.presence_of_element_located((By.ID, "documentsList")))

            html = driver.page_source
            self.get_reports(html)

            WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#DocumentFolderGrid .k-i-arrow-60-right")))
            next_page = driver.find_element(By.CSS_SELECTOR, "#DocumentFolderGrid .k-i-arrow-60-right")

            if page == 0:
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

            ActionChains(driver).move_to_element(next_page).perform()

            if page != self.num_pages-1:
                WebDriverWait(driver, 220).until(EC.element_to_be_clickable((By.XPATH, '//*[@id="DocumentFolderGrid"]/div/a[3]/span')))
                driver.find_element(By.XPATH, '//*[@id="DocumentFolderGrid"]/div/a[3]/span').click() 

if __name__ == '__main__':
    
    try:
        fetcher = fetch_reports(wait_for_initial_page_load=120)
        fetcher.fetch_all()
        print('Finished fetching files successfully.')
    
    except Exception:
        print('Error occurred! check your internet connection or adjust waiting parameters.')
