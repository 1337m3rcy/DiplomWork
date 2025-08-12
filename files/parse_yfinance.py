import yfinance as yf
import pandas as pd
import os

# Получаем список тикеров S&P 500
url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
df = pd.read_html(url, header=0)[0]
tickers = df['Symbol'].tolist()

# Периоды, которые надо скачать
periods = ["1y", "2y", "5y", "10y"]

# Настройки
chunk_size = 1_048_000  # максимум строк в одном файле
output_dir = "datasets_sasha"
os.makedirs(output_dir, exist_ok=True)

# Проходим по каждому периоду
for period in periods:
    print(f"\n📥 Сбор данных за период: {period}")
    all_data = []

    for ticker in tickers:
        try:
            dat = yf.Ticker(ticker)
            security_name = dat.info.get('longName', ticker)  # безопасный доступ

            dat_history = dat.history(period=period)
            if dat_history.empty:
                continue

            dat_history = dat_history.reset_index()  # сохраняем Date как столбец
            dat_history["Symbol"] = ticker
            dat_history["Security Name"] = security_name

            dat_history = dat_history[
                ["Date", "Symbol", "Security Name", "Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
            ]

            all_data.append(dat_history)

        except Exception as ex:
            print(f"[{ticker}] Ошибка: {ex}")

    if all_data:
        df_final = pd.concat(all_data, ignore_index=True)

        if period == "10y":
            # Разбиваем на части
            num_parts = (len(df_final) // chunk_size) + 1

            for i in range(num_parts):
                start = i * chunk_size
                end = start + chunk_size
                df_chunk = df_final.iloc[start:end]
                df_chunk.to_csv(f"{output_dir}/stock_{period}_part{i+1}.csv", index=False, encoding="utf-8-sig")

            print(f"✅ Готово. Сохранено {num_parts} файлов для периода {period}.")
        else:
            # Сохраняем в один файл
            df_final.to_csv(f"{output_dir}/stock_{period}.csv", index=False, encoding="utf-8-sig")
            print(f"✅ Готово. Сохранён файл stock_{period}.csv")
    else:
        print(f"⚠️ Нет данных за {period}, файл не создан.")
