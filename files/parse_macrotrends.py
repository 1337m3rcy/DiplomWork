import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import json
import time
import random

profiles = ["income-statement", "balance-sheet", "cash-flow-statement"]

with open("tickers_list.txt", "r", encoding="utf-8-sig") as f:
    tickers = [ticker.strip() for ticker in f.readlines()]
    
    

# Список User-Agent'ов для смены
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
]

# Используем сессию для сохранения cookies
session = requests.Session()

def fetch_page(url, max_retries=5):
    for attempt in range(max_retries):
        try:
            headers = {
                f'User-Agent': random.choice(USER_AGENTS),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3',
                # 'Accept-Encoding': 'gzip, deflate, br, zstd',
                'Connection': 'keep-alive',
                'Cookie': 'cf_clearance=gqiPVXbW5Tw3dCiH_0bMNSXr886uWa4aP7sRuBgQ5PU-1742821684-1.2.1.1-p0PKaRNTcQp_SjhMCt6_PWGkPPBl0yJNGGDr35jdKN0mpNN6vz8tR.mOMJ2ruAnDcutrK04xsELHx8N0nucXhGXxwFKxyGdyLfKF8PSgeoDJC7K1Nq_9za4GSvPSX1AiTLw_eNW7NqbB4ElfRaWkG00PeYAMLqUIxdOB6GEtd9U45dw_f9E_jcucnOobolOvexvtwqLCX.BRu8SWs9zJtXUkeNjPeRfebbHKWTF9bItSCb1r61fOlsOw.hCfNO9tpt0xTN9c_1YgFtGoyodb_.W17AvAwFq1lmD84isED3DRo3QOS1s7R1ELGJh2cXWUzf4cHPUlV2jDygHMZh_5ohH57S1GNSK02mZgOou2.bA',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'cross-site',
                'Priority': 'u=0, i',
            }
            headers = headers
            response = session.get(url, headers=headers)

            if response.status_code == 200:
                return response.text
            elif response.status_code == 429:
                wait_time = random.randint(15, 30)  # Увеличиваем задержку при 429
                print(f"⚠️ [{attempt+1}/{max_retries}] Ошибка 429. Ждём {wait_time} сек...")
                time.sleep(wait_time)
            else:
                print(f"⚠️ [{attempt+1}/{max_retries}] Ошибка {response.status_code} при загрузке {url}")
                time.sleep(5)
        except requests.exceptions.RequestException as e:
            print(f"⚠️ [{attempt+1}/{max_retries}] Ошибка сети: {e}")
            time.sleep(5)

    print(f"Не удалось загрузить {url} после {max_retries} попыток")
    return None

for ticker in tickers:
    all_data = []

    for profile in profiles:
        url_macrotrends = f"https://www.macrotrends.net/stocks/charts/{ticker}/apple/{profile}"
        print(f"Загружаем данные: {url_macrotrends}")

        page_content = fetch_page(url_macrotrends)
        if not page_content:
            continue

        soup = BeautifulSoup(page_content, "html.parser")
        script_tag = soup.find("script", string=re.compile("var originalData ="))
        if not script_tag:
            print(f"Данные не найдены на {url_macrotrends}")
            continue

        json_text = re.search(r"var originalData = (\[.*?\]);", script_tag.text, re.DOTALL)
        if not json_text:
            print(f"Ошибка парсинга JSON для {ticker} ({profile})")
            continue

        json_data = json.loads(json_text.group(1))

        for entry in json_data:
            row = {"Ticker": ticker, "Profile": profile}
            row["Metric"] = BeautifulSoup(entry["field_name"], "html.parser").text.strip()
            for year, value in entry.items():
                if re.match(r"\d{4}-\d{2}-\d{2}", year):
                    row[year] = value
            all_data.append(row)

        time.sleep(random.randint(5, 15))  # Случайная задержка между 5 и 15 сек

    if all_data:
        df = pd.DataFrame(all_data)
        output_file = f"{ticker}_financials.csv"
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
        print(f"Данные для {ticker} сохранены в {output_file}")
    else:
        print(f"Данных для {ticker} не найдено")

print("Парсинг завершён!")
