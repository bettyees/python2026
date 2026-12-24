import pandas as pd

data_file = "places.csv"

places = pd.read_csv(data_file)

cities1 = places["city"].drop_duplicates().sort_values().tolist()
categories1 = places["category"].drop_duplicates().sort_values().tolist()


def records(frame):
    return frame.to_dict(orient="records")


def stats():
    free_count = len(places.loc[places["is_free"] == True])
    return {
        "total": int(len(places)),
        "cities": int(len(cities1)),
        "categories": int(len(categories1)),
        "free_count": int(free_count),
        "free_percent": round(free_count / len(places) * 100, 1),
        "online_count": int(len(places.loc[places["has_online_tickets"] == True])),
        "reviews": int(places["reviews_count"].sum()),
        "avg_rating": round(places["rating"].mean(), 2),
    }


def city_cards():
    summary = places.groupby("city", as_index=False).agg(
        places=("place_id", "count"),
        rating=("rating", "mean"),
        reviews=("reviews_count", "sum"),
        free_share=("is_free", "mean"),
        online_share=("has_online_tickets", "mean"),
    )
    summary["free_percent"] = (summary["free_share"] * 100).round(0).astype(int)
    summary = summary.sort_values("places", ascending=False)
    return records(summary)


def category_cards():
    summary = places.groupby("category", as_index=False).agg(
        places=("place_id", "count"),
        rating=("rating", "mean"),
    )
    summary = summary.sort_values("places", ascending=False)
    return records(summary)


def popular_places(limit=6):
    high = places.loc[
        (places["rating"] >= 4.5) &
        (places["reviews_count"] >= 226)
    ]
    high = high.sort_values(
        by=["reviews_count", "rating"],
        ascending=[False, False],
    )
    return records(high.head(limit))


def filter_places(
    city="",
    category="",
    max_price=None,
    free=False,
    online=False,
    min_rating=0.0,
    sort="rating",
):
    result = places.copy()

    if city != "":
        result = result.loc[result["city"] == city]
    if category != "":
        result = result.loc[result["category"] == category]
    if max_price is not None:
        result = result.loc[result["price_rub"] <= max_price]
    if free:
        result = result.loc[result["is_free"] == True]
    if online:
        result = result.loc[result["has_online_tickets"] == True]
    if min_rating > 0:
        result = result.loc[result["rating"] >= min_rating]

    if sort == "reviews":
        result = result.sort_values(
            by=["reviews_count", "rating"],
            ascending=[False, False],
        )
    elif sort == "price":
        result = result.sort_values(
            by=["price_rub", "rating"],
            ascending=[True, False],
        )
    elif sort == "name":
        result = result.sort_values(by=["name"], ascending=[True])
    else:
        result = result.sort_values(
            by=["rating", "reviews_count"],
            ascending=[False, False],
        )

    return result


def get_place(place_id):
    found = places.loc[places["place_id"] == place_id]
    if len(found) == 0:
        return None
    return found.to_dict(orient="records")[0]


def get_places(place_ids):
    result = []
    for place_id in place_ids:
        place = get_place(place_id)
        if place is not None:
            result.append(place)
    return result


def similar_places(place, limit=3):
    result = places.loc[
        (places["city"] == place["city"]) &
        (places["category"] == place["category"]) &
        (places["place_id"] != place["place_id"])
    ]
    result = result.sort_values(
        by=["rating", "reviews_count"],
        ascending=[False, False],
    )
    return records(result.head(limit))
