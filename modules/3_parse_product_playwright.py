"""

Third task which parses all the required information: (to be specified)

Using browser automation through Playwright:
site homepage -> search -> first result -> product page

"""

from load_django import *
from parser_app.models import *

import sys
from pprint import pprint
from urllib.parse import urljoin

sys.stdout.reconfigure(encoding='utf-8')

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

SEARCH_QUERY = 'Apple iPhone 15 128GB Black'

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
        viewport={'width': 1920, 'height': 1080},
    )

    page.goto('https://brain.com.ua/ukr/', wait_until='domcontentloaded')
    page.wait_for_load_state('networkidle')

    search_box = page.locator('input.quick-search-input:visible').first
    search_box.click()
    search_box.fill(SEARCH_QUERY)
    search_button = page.locator('input.qsr-submit')
    with page.expect_navigation():
        search_button.click()

    assert '/search/' in page.url, f'search did not navigate to results page, landed on {page.url}'

    first_card = page.locator('div.product-wrapper').first
    title_link = first_card.locator('.br-pp-img-grid a:has(img)').first
    with page.expect_navigation():
        title_link.click()

    page.wait_for_selector('h1', state='attached')

    url = page.url
    soup = BeautifulSoup(page.content(), 'html.parser')

    browser.close()

data = {'source': 'playwright'}

try:
    data['title'] = soup.h1.text.strip()
except AttributeError:
    data['title'] = None

try:
    data['color'] = soup.find('span', string="Колір").find_next_sibling('span').text.strip()
except AttributeError:
    data['color'] = None

try:
    data['memory'] = soup.find('span', string="Вбудована пам'ять").find_next_sibling('span').text.strip()
except AttributeError:
    data['memory'] = None

try:
    data['manufacturer'] = soup.find('span', string="Виробник").find_next_sibling('span').text.strip()
except AttributeError:
    data['manufacturer'] = None

try:
    price_block = soup.find('div', attrs={'class': 'main-price-block'})
    old_price = price_block.find('div', attrs={'class': 'br-pr-op'})
    if old_price:
        data['price'] = old_price.find('div', attrs={'class': 'price-wrapper'}).get_text(' ', strip=True)
        data['price_promo'] = price_block.find('div', attrs={'class': 'br-pr-np'}).find('div', attrs={'class': 'price-wrapper'}).get_text(' ', strip=True)
    else:
        data['price'] = price_block.find('div', attrs={'class': 'br-pr-np'}).find('div', attrs={'class': 'price-wrapper'}).get_text(' ', strip=True)
        data['price_promo'] = None
except AttributeError:
    data['price'] = None
    data['price_promo'] = None

try:
    images = soup.find('div', attrs={'class': 'br-image-links'}).find_all('img', attrs={'class': 'br-main-img'})
    photos = [urljoin(url, img.get('data-src') or img.get('src')) for img in images if img.get('data-src') or img.get('src')]
    data['photos'] = photos or None
except AttributeError:
    data['photos'] = None

try:
    data['product_code'] = soup.find('span', attrs={'class': 'br-pr-code-val'}).text.strip()
except AttributeError:
    data['product_code'] = None

try:
    data['reviews_count'] = soup.find('a', attrs={'class': 'reviews-count'}).find('span').text.strip()
except AttributeError:
    data['reviews_count'] = None

try:
    data['screen_diagonal'] = soup.find('span', string="Діагональ екрану").find_next_sibling('span').text.strip()
except AttributeError:
    data['screen_diagonal'] = None

try:
    data['display_resolution'] = soup.find('span', string="Роздільна здатність екрану").find_next_sibling('span').text.strip()
except AttributeError:
    data['display_resolution'] = None

try:
    characteristics = {}
    for container in soup.find_all('div', attrs={'class': 'br-pr-chr'}):
        for group in container.find_all('div', attrs={'class': 'br-pr-chr-item'}):
            for row in group.find_all('div'):
                spans = row.find_all('span', recursive=False)
                if len(spans) == 2:
                    key = spans[0].text.strip()
                    value = ' '.join(spans[1].text.split())
                    characteristics[key] = value
    data['characteristics'] = characteristics or None
except AttributeError:
    data['characteristics'] = None

pprint(data)

product, created = Product.objects.get_or_create(url=url, source=data['source'])
for field, value in data.items():
    setattr(product, field, value)
product.save()