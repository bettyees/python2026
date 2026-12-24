import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

data_file = "places.csv"
df = pd.read_csv(data_file)

print("1. Структура данных")
print("Размер таблицы:", df.shape)
print("Столбцы:", df.columns.tolist())
print("Типы данных:")
print(df.dtypes)
print("Пропуски:")
print(df.isna().sum())
print("Повторные строки:", df.duplicated().sum())
print("Повторные place_id:", df["place_id"].duplicated().sum())

print("\n2. Общие характеристики")
print(df[["rating", "reviews_count", "price_rub", "avg_visit_minutes"]].describe().round(2))
ratings = np.array(df["rating"])
reviews = np.array(df["reviews_count"])

print("Средний рейтинг:", np.mean(ratings))
print("Всего отзывов:", np.sum(reviews))

free_places = df.loc[df["is_free"] == True]
paid_places = df.loc[df["is_free"] == False]
online_places = df.loc[df["has_online_tickets"] == True]

print("\nБесплатных объектов:", len(free_places))
print("Доля бесплатных, %:", free_places.shape[0] / df.shape[0] * 100)
print("Платных объектов:", len(paid_places))
print("Средняя цена платного билета:", paid_places["price_rub"].mean())
print("Максимальная цена билета:", paid_places["price_rub"].max())
print("Объектов с онлайн-билетами:", len(online_places))
print("Доля онлайн-билетов среди всех объектов, %:",
      online_places.shape[0] / df.shape[0] * 100)
print("Доля онлайн-билетов среди платных, %:",
      online_places.shape[0] / paid_places.shape[0] * 100)

print("\n3. Ценовые сегменты")
print(df["price_segment"].value_counts())

print("\n4. Города")
city_summary = df.groupby("city", as_index=False).agg(
    places=("place_id", "count"),
    mean_rating=("rating", "mean"),
    reviews=("reviews_count", "sum"),
    free_share=("is_free", "mean"),
    online_share=("has_online_tickets", "mean")
)
print("Минимум объектов в городе:", city_summary["places"].min())
print("Максимум объектов в городе:", city_summary["places"].max())

city_category = df[["city", "category"]].drop_duplicates()
print("Число категорий по городам:")
print(city_category.groupby("city").size())

print("\n5. Категории")
category_summary = df.groupby("category", as_index=False).agg(
    places=("place_id", "count"),
    mean_rating=("rating", "mean"),
    reviews=("reviews_count", "sum"),
    free_share=("is_free", "mean"),
    mean_price=("price_rub", "mean"),
    online_share=("has_online_tickets", "mean"),
    mean_visit=("avg_visit_minutes", "mean")
)
category_summary["share"] = category_summary["places"] / len(df) * 100
category_summary = category_summary.sort_values("places", ascending=False)
print(category_summary.round(2))

print("\n6. Качество и популярность")
rating_threshold = 4.5
high_quality = df.loc[
    df["rating"] >= rating_threshold
]
print("Мест с рейтингом от 4,5:", len(df.loc[df["rating"] >= rating_threshold]))
print("Бесплатных мест с рейтингом от 4,5:",
      len(df.loc[(df["rating"] >= rating_threshold) & (df["is_free"] == True)]))
print("\nТоп-8 мест по числу отзывов среди прошедших порог:")
print(high_quality.sort_values("reviews_count", ascending=False)[
    ["city", "name", "category", "rating", "reviews_count", "price_rub"]
].head(8))

print("\n=7. Часы работы и длительность визита")
print("Круглосуточно:", len(df.loc[df["is_24h"] == True]))
print("Закрыты по понедельникам:", len(df.loc[df["closed_monday"] == True]))
print("Нарушения интервала open_hour / close_hour:",
      len(df.loc[df["open_hour"] >= df["close_hour"]]))
print("Средний визит, минут:", df["avg_visit_minutes"].mean())

print("\n8. Пример выдачи по городу")
city_name = "Казань"
kazan = df.loc[df["city"] == city_name].sort_values(
    by=["rating", "reviews_count"],
    ascending=[False, False]
)
print("Город:", city_name)
print(kazan[["name", "category", "rating", "working_hours", "price_rub"]].head(5))

print("\n9. Графики")

# График 1. Топ-5 городов по числу объектов
top_cities = city_summary.head(5)

plt.figure(figsize=(10, 5))
plt.bar(top_cities["city"], top_cities["places"])
plt.title("Топ-5 городов по числу объектов")
plt.xlabel("Город")
plt.ylabel("Число объектов")
plt.grid()
plt.tight_layout()
plt.show()

# График 2. Число объектов по категориям
category_labels = [
    "Достоприм.", "Музеи", "Парки", "Развлеч.",
    "Храмы", "Театры", "Галереи", "Смотровые", "Зоопарки"
]

plt.figure(figsize=(12, 5))
plt.bar(category_labels, category_summary["places"])
plt.title("Число объектов по категориям")
plt.xlabel("Категория")
plt.ylabel("Число объектов")
plt.grid()
plt.tight_layout()
plt.show()

# График 3. Структура каталога по стоимости билета
price_counts = df["price_segment"].value_counts()

plt.figure(figsize=(7, 5))
plt.pie(price_counts, labels=price_counts.index, autopct="%1.1f%%")
plt.title("Структура каталога по стоимости билета")
plt.tight_layout()
plt.show()

# График 4. Доля объектов с онлайн-билетами по категориям
online = category_summary.sort_values("online_share", ascending=False)
online_labels = [
    "Театры", "Развлеч.", "Зоопарки", "Музеи", "Смотровые",
    "Галереи", "Достоприм.", "Парки", "Храмы"
]

plt.figure(figsize=(12, 5))
plt.bar(online_labels, online["online_share"] * 100)
plt.title("Доля объектов с онлайн-билетами по категориям")
plt.xlabel("Категория")
plt.ylabel("Доля объектов, %")
plt.grid()
plt.tight_layout()
plt.show()

# График 5. Средняя продолжительность визита по категориям
visit = category_summary.sort_values("mean_visit", ascending=False)
visit_labels = [
    "Театры", "Зоопарки", "Развлеч.", "Музеи", "Парки",
    "Достоприм.", "Галереи", "Смотровые", "Храмы"
]

plt.figure(figsize=(12, 5))
plt.bar(visit_labels, visit["mean_visit"])
plt.title("Средняя продолжительность визита по категориям")
plt.xlabel("Категория")
plt.ylabel("Минут на визит")
plt.grid()
plt.tight_layout()
plt.show()