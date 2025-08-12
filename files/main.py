import yfinance as yf
import pandas as pd
import json


url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
df = pd.read_html(url, header=0)[0]

tickers = df['Symbol'].tolist()

periods = ["1mo", "6mo", "1y", "2y", "5y", "10y"]
   

for period in periods:
    all_data = []
    
    for ticker in tickers:
        try:
            dat = yf.Ticker(ticker)
            
            security_name = dat.info['longName']
                
            dat_history = dat.history(period=period)
            
            dat_history["Symbol"] = ticker
            dat_history["Security Name"] = security_name

            dat_history = dat_history[
                ["Symbol", "Security Name", "Open", "High", "Low", "Close", "Volume", "Dividends", "Stock Splits"]
            ]

            # Добавляем в общий список
            all_data.append(dat_history)
        except Exception as ex:
            print(f"Error: {ex}")
        
    if all_data:
        df_final = pd.concat(all_data, ignore_index=True)
        df_final.to_csv(f"datasets/stock_{period}.csv", index=False, encoding="utf-8-sig")
    else:
        print(f"Нет данных за {period}, файл не создан.")
