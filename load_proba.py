import requests
import concurrent.futures
from time import perf_counter
import psutil
import os

# ТЕСТОВЫЕ URL прямо здесь
TEST_URLS = [
    "https://dental-first.ru/catalog/stomatologicheskie-materialy/plombirovochnye-materialy-shpritsy/shpritsy-estelite-/estelite-posterior/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/terapevticheskie/pakery/",
    "https://dental-first.ru/catalog/stomatologicheskoe-oborudovanie/endomotory/endomotory-eighteeth/",
    "https://dental-first.ru/catalog/zubotekhnicheskoe-oborudovanie/shlifmotory-i-boksy/",
    "https://dental-first.ru/catalog/stomatologicheskie-instrumenty/khirurgiya-pakistan/shchiptsy-sammar-int/"
]

def test_req(url):
    """Проверяет успешность запроса"""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=5)
        return response.status_code == 200
    except:
        return False

def load_test(num_requests=10):
    """Нагрузочный тест: num_requests на каждый URL"""
    total_requests = len(TEST_URLS) * num_requests
    start_time = perf_counter()
    
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss / 1024 / 1024
    
    print(f"🚀 Нагрузка: {num_requests}x{len(TEST_URLS)} = {total_requests} запросов")
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        # Создаем все запросы
        futures = []
        for _ in range(num_requests):
            for url in TEST_URLS:
                futures.append(executor.submit(test_req, url))
        
        # Считаем успешные
        successful = sum(f.result() for f in concurrent.futures.as_completed(futures))
    
    time_taken = perf_counter() - start_time
    mem_after = process.memory_info().rss / 1024 / 1024
    
    print(f"\n✅ Результаты:")
    print(f"   Успешно: {successful}/{total_requests}")
    print(f"   Время: {time_taken:.2f}s")
    print(f"   Запросов/с: {total_requests/time_taken:.0f}")
    print(f"   Память: {mem_after-mem_before:.1f} MB")

if __name__ == "__main__":
    load_test(10)  # 10 запросов на каждый URL = 50 всего
