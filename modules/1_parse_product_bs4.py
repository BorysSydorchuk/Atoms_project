"""

First task which parses all the required information: (to be specified)

Using parsing through BS4

"""

from load_django import *
from parser_app.models import *

import sys
from pprint import pprint
from urllib.parse import urljoin

sys.stdout.reconfigure(encoding='utf-8')

import requests
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
    'Referer': 'https://www.google.com/',
    'Connection': 'keep-alive',
    'Cache-Control': 'no-cache',
    'Pragma': 'no-cache',
    'Upgrade-Insecure-Requests': '1',
    'DNT': '1',  # Do Not Track
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
    'TE': 'Trailers',  # Transfer Encoding
}

url = f'https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html'

r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, 'html.parser')

data = {'source': 'bs4'}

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