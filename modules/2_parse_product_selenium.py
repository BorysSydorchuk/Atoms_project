"""

Second task which parses all the required information: (to be specified)

Using browser automation through Selenium:
site homepage -> search -> first result -> product page

"""

from load_django import *
from parser_app.models import *

import sys
from pprint import pprint
from urllib.parse import urljoin

sys.stdout.reconfigure(encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

SEARCH_QUERY = 'Apple iPhone 15 128GB Black'

options = Options()
options.add_argument('--headless=new')
options.add_argument('--window-size=1920,1080')
options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')

driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 20)

driver.get('https://brain.com.ua/ukr/')

search_box = wait.until(lambda d: next(
    (i for i in d.find_elements(By.CSS_SELECTOR, 'input.quick-search-input') if i.is_displayed()),
    None,
))
search_box.click()
search_box.send_keys(SEARCH_QUERY)

search_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input.qsr-submit')))
search_button.click()

wait.until(EC.url_contains('/search/'))

first_card = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div.product-wrapper')))
first_card.find_element(By.CSS_SELECTOR, '.br-pp-img-grid a').click()

wait.until(EC.presence_of_element_located((By.TAG_NAME, 'h1')))

url = driver.current_url

data = {'source': 'selenium'}

try:
    data['title'] = driver.find_element(By.TAG_NAME, 'h1').get_attribute('textContent').strip()
except NoSuchElementException:
    data['title'] = None

try:
    data['color'] = driver.find_element(By.XPATH, '//span[text()="Колір"]/following-sibling::span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['color'] = None

try:
    data['memory'] = driver.find_element(By.XPATH, '//span[text()="Вбудована пам\'ять"]/following-sibling::span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['memory'] = None

try:
    data['manufacturer'] = driver.find_element(By.XPATH, '//span[text()="Виробник"]/following-sibling::span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['manufacturer'] = None

try:
    price_block = driver.find_element(By.XPATH, '//div[contains(@class, "main-price-block")]')
    try:
        old_price = price_block.find_element(By.XPATH, './/div[contains(@class, "br-pr-op")]')
    except NoSuchElementException:
        old_price = None
    if old_price:
        data['price'] = ' '.join(old_price.find_element(By.XPATH, './/div[contains(@class, "price-wrapper")]').get_attribute('textContent').split())
        data['price_promo'] = ' '.join(price_block.find_element(By.XPATH, './/div[contains(@class, "br-pr-np")]').find_element(By.XPATH, './/div[contains(@class, "price-wrapper")]').get_attribute('textContent').split())
    else:
        data['price'] = ' '.join(price_block.find_element(By.XPATH, './/div[contains(@class, "br-pr-np")]').find_element(By.XPATH, './/div[contains(@class, "price-wrapper")]').get_attribute('textContent').split())
        data['price_promo'] = None
except NoSuchElementException:
    data['price'] = None
    data['price_promo'] = None

try:
    gallery = driver.find_element(By.XPATH, '//div[contains(@class, "br-image-links")]')
    images = gallery.find_elements(By.XPATH, './/img[contains(@class, "br-main-img")]')
    photos = [urljoin(url, img.get_attribute('data-src') or img.get_attribute('src')) for img in images if img.get_attribute('data-src') or img.get_attribute('src')]
    data['photos'] = photos or None
except NoSuchElementException:
    data['photos'] = None

try:
    data['product_code'] = driver.find_element(By.XPATH, '//span[contains(@class, "br-pr-code-val")]').get_attribute('textContent').strip()
except NoSuchElementException:
    data['product_code'] = None

try:
    data['reviews_count'] = driver.find_element(By.XPATH, '//a[contains(@class, "reviews-count")]').find_element(By.TAG_NAME, 'span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['reviews_count'] = None

try:
    data['screen_diagonal'] = driver.find_element(By.XPATH, '//span[text()="Діагональ екрану"]/following-sibling::span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['screen_diagonal'] = None

try:
    data['display_resolution'] = driver.find_element(By.XPATH, '//span[text()="Роздільна здатність екрану"]/following-sibling::span').get_attribute('textContent').strip()
except NoSuchElementException:
    data['display_resolution'] = None

try:
    characteristics = {}
    containers = driver.find_elements(By.XPATH, '//div[contains(@class, "br-pr-chr")]')
    for container in containers:
        groups = container.find_elements(By.XPATH, './/div[contains(@class, "br-pr-chr-item")]')
        for group in groups:
            rows = group.find_elements(By.XPATH, './/div')
            for row in rows:
                spans = row.find_elements(By.XPATH, './span')
                if len(spans) == 2:
                    key = spans[0].get_attribute('textContent').strip()
                    value = ' '.join(spans[1].get_attribute('textContent').split())
                    characteristics[key] = value
    data['characteristics'] = characteristics or None
except NoSuchElementException:
    data['characteristics'] = None

driver.quit()

pprint(data)

product, created = Product.objects.get_or_create(url=url, source=data['source'])
for field, value in data.items():
    setattr(product, field, value)
product.save()
