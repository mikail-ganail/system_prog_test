# api_finder.py
import requests
from bs4 import BeautifulSoup
import re
import json

TEST_URLS = [
    "https://dental-first.ru/catalog/stomatologicheskie-materialy/plombirovochnye-materialy-shpritsy/shpritsy-estelite-/estelite-posterior/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/terapevticheskie/pakery/",
    "https://dental-first.ru/catalog/stomatologicheskoe-oborudovanie/endomotory/endomotory-eighteeth/",
    "https://dental-first.ru/catalog/zubotekhnicheskoe-oborudovanie/shlifmotory-i-boksy/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/khirurgiya-pakistan/shchiptsy-sammar-int/"
]

def find_api(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    resp = requests.get(url, headers=headers)
    soup = BeautifulSoup(resp.text, 'html.parser')
    
    # Ищем AJAX URL в скриптах
    apis = []
    for script in soup.find_all('script'):
        if script.string:
            # Bitrix API (популярная CMS)
            bitrix = re.findall(r'"/bitrix/[^"]*ajax[^"]*"', script.string)
            apis.extend(bitrix)
            
            # JSON данные товаров
            json_data = re.findall(r'\[{[^}]*"NAME"[^}]*\}', script.string, re.DOTALL)
            if json_data:
                print("🔍 НАЙДЕНЫ ТОВАРЫ В JS!")
                print(json_data[0][:200])
    
    print(f"🔍 API для {url}: {apis}")
    return apis

for url in TEST_URLS[:2]:  # Первые 2 для скорости
    find_api(url)
