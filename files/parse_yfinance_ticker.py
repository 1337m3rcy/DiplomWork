import yfinance as yf
import pandas as pd
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

# Сопоставление биржевых суффиксов для Yahoo Finance
exchange_map = {
    "NL": ".AS",     # Amsterdam
    "FR": ".PA",     # Paris
    "ETR": ".DE",    # Frankfurt
    "MIL": ".MI",    # Milan
    "LSE": ".L",     # London
    "AMS": ".AS",    # Amsterdam (альтернативное обозначение)
}

# Загрузка тикеров из файла
with open("all_tickers_cleaned_part_1.txt", "r", encoding="utf-8-sig") as file:
    raw_tickers = [line.strip() for line in file if line.strip()]

# Периоды, которые надо скачать
periods = ["10y"]

# Настройки
chunk_size = 1_000_000
output_dir = "datasets_yfinance_10y"
os.makedirs(output_dir, exist_ok=True)

def fetch_ticker_data(base_ticker, period):
    for suffix in exchange_map.values():
        yf_ticker = base_ticker + suffix
        try:
            dat = yf.Ticker(yf_ticker)
            dat_history = dat.history(period=period)

            if dat_history.empty:
                continue

            security_name = dat.info.get('longName', yf_ticker)
            dat_history = dat_history.reset_index()
            dat_history["Symbol"] = yf_ticker
            dat_history["Security Name"] = security_name

            dat_history = dat_history[
                ["Date", "Symbol", "Security Name", "Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
            ]

            print(f"[✓] Данные получены: {yf_ticker}")
            return dat_history

        except Exception:
            continue

    print(f"[INFO] Не удалось получить данные для: {base_ticker}")
    return None

# Используем многопоточность
for period in periods:
    print(f"\n📥 Сбор данных за период: {period}")
    all_data = []

    with ThreadPoolExecutor(max_workers=16) as executor:
        futures = [executor.submit(fetch_ticker_data, ticker, period) for ticker in raw_tickers]
        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                all_data.append(result)

    if all_data:
        df_final = pd.concat(all_data, ignore_index=True)
        num_parts = (len(df_final) // chunk_size) + 1

        for i in range(num_parts):
            start = i * chunk_size
            end = start + chunk_size
            df_chunk = df_final.iloc[start:end]
            df_chunk.to_csv(f"{output_dir}/stock_{period}_part{i+1}.csv", index=False, encoding="utf-8-sig")

        print(f"✅ Готово. Сохранено {num_parts} файлов для периода {period}.")
    else:
        print(f"⚠️ Нет данных за {period}, файл не создан.")
