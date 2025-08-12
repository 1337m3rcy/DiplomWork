import json

# Пути к файлам
TICKERS_FILE = "tickers_list.txt"
INPUT_JSON = "polygon_news_sample.json"  # Исходный JSON с новостями
OUTPUT_JSON = "filtered_news.json"

# Шаг 1: Загрузка тикеров
with open(TICKERS_FILE, "r", encoding="utf-8") as f:
    tickers = set(line.strip().upper() for line in f if line.strip())

# Шаг 2: Загрузка новостей
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    articles = json.load(f)

# Шаг 3: Фильтрация по тикерам
filtered_articles = []

for article in articles:
    article_tickers = set(article.get("tickers", []))
    if tickers.intersection(article_tickers):
        filtered_articles.append(article)

# Шаг 4: Сохранение в новый файл
with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(filtered_articles, f, indent=2, ensure_ascii=False)

print(f"✅ Найдено и сохранено {len(filtered_articles)} статей в {OUTPUT_JSON}")
