import pandas as pd

# Загрузка данных из CSV-файла
df = pd.read_csv('datasets_date/stock_1mo.csv')

# Составляем словарь с уникальными тикерами и названиями компаний
tickers_dict = {}

# Обрабатываем строки, используя столбцы Symbol и Security Name
for _, row in df.iterrows():
    ticker = row['Symbol']
    company_name = row['Security Name']
    
    if pd.notna(ticker) and pd.notna(company_name):
        tickers_dict[ticker] = company_name

# Сохраняем словарь в текстовый файл (по строкам: TICKER: NAME)
with open('tickers_dict.txt', 'w', encoding='utf-8') as file:
    for ticker, name in tickers_dict.items():
        file.write(f"{ticker}: {name}\n")
