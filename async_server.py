import aiohttp
import asyncio
from bs4 import BeautifulSoup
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

async def parse_page(session, url):
    print(f"Async: {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }
    
    try:
        async with session.get(url, headers=headers, timeout=15) as response:
            text = await response.text()
            soup = BeautifulSoup(text, 'html.parser')
            
            selectors = [
                'a.product-item__title',
                '.product-item-title a',
                '.product-title',
                '[itemprop="name"]',
                'h3 a',
                '.goods-title a'
            ]
            
            all_names = []
            for selector in selectors:
                elements = soup.select(selector)
                for elem in elements:
                    name = elem.get_text(strip=True)
                    if name and 10 < len(name) < 150:
                        all_names.append(name)
            
            unique_names = list(set(all_names))[:30]
            print(f"    Товаров: {len(unique_names)}")
            return {url: unique_names}
            
    except Exception as e:
        print(f"    Ошибка: {e}")
        return {url: []}

async def async_server():
    start_time = perf_counter()
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss / 1024 / 1024
    
    print("Асинхронный парсер")
    
    connector = aiohttp.TCPConnector(limit=10, limit_per_host=3)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [parse_page(session, url) for url in TEST_URLS]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_results = {}
        for result in results:
            if isinstance(result, dict):
                all_results.update(result)
    
    total_products = sum(len(names) for names in all_results.values())
    
    with open('async_results.txt', 'w', encoding='utf-8') as f:
        f.write(f"Всего товаров: {total_products}\n\n")
        for url, names in all_results.items():
            f.write(f"=== {url} ===\n")
            for name in names:
                f.write(name + '\n')
            f.write(f"На странице: {len(names)}\n\n")
    
    time_taken = perf_counter() - start_time
    mem_after = process.memory_info().rss / 1024 / 1024
    
    print("\n" + "="*50)
    print(f"Асинхронный:")
    print(f"   Товаров: {total_products}")
    print(f"   Время: {time_taken:.2f}s")
    print(f"   Память: {mem_after-mem_before:.1f} MB")
    print("async_results.txt")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(async_server())
