import requests
from bs4 import BeautifulSoup
import concurrent.futures
from time import perf_counter
import psutil
import os

TEST_URLS = [
    "https://dental-first.ru/catalog/stomatologicheskie-materialy/plombirovochnye-materialy-shpritsy/shpritsy-estelite-/estelite-posterior/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/terapevticheskie/pakery/",
    "https://dental-first.ru/catalog/stomatologicheskoe-oborudovanie/endomotory/endomotory-eighteeth/",
    "https://dental-first.ru/catalog/zubotekhnicheskoe-oborudovanie/shlifmotory-i-boksy/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/khirurgiya-pakistan/shchiptsy-sammar-int/"
]

def parse_page(url):
    print(f"Парсим: {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        print(f"   Статус: {response.status_code}")

        soup = BeautifulSoup(response.text, 'html.parser')

        # Набор селекторов под разные варианты разметки
        selectors = [
            'a.product-item__title',
            '.product-item-title a',
            '.product-title',
            '.catalog-element-name',
            '[itemprop="name"]',
            'h3 a',
            '.goods-title a',
            '.item-title a',
            '.product-name',
            'div.title a'
        ]

        all_names = []
        for selector in selectors:
            elements = soup.select(selector)
            print(f"   '{selector}': {len(elements)}")
            for elem in elements:
                name = elem.get_text(strip=True)
                if name and 10 < len(name) < 150:
                    all_names.append(name)

        unique_names = list(set(all_names))[:30]  # уникальные, максимум 30 на страницу
        print(f"   Найдено товаров: {len(unique_names)}")
        return {url: unique_names}

    except Exception as e:
        print(f"    Ошибка: {e}")
        return {url: []}

def threading_server():
    start_time = perf_counter()
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss / 1024 / 1024

    print("Многопоточный парсер (5 потоков)")

    all_results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(parse_page, TEST_URLS))
        for result in results:
            all_results.update(result)

    total_products = sum(len(names) for names in all_results.values())

    with open('threading_results.txt', 'w', encoding='utf-8') as f:
        f.write(f"Всего товаров: {total_products}\n\n")
        for url, names in all_results.items():
            f.write(f"=== {url} ===\n")
            for name in names:
                f.write(name + '\n')
            f.write(f"На странице: {len(names)}\n\n")

    time_taken = perf_counter() - start_time
    mem_after = process.memory_info().rss / 1024 / 1024

    print("\n" + "="*50)
    print(f"Многопоточный:")
    print(f"   Товаров: {total_products}")
    print(f"   Время: {time_taken:.2f}s")
    print(f"   Память: {mem_after - mem_before:.1f} MB")
    print("   📄 threading_results.txt")
    print("="*50)

if __name__ == "__main__":
    threading_server()
