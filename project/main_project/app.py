from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
import uvicorn

import data_service
import storage

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


def common_context(page):
    return {
        "page": page,
        "cities": data_service.cities1,
        "categories": data_service.categories1,
        "plan_count": storage.count_plan(),
        "plan_ids": storage.get_plan_ids(),
    }


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    context = common_context("home")
    context["stats"] = data_service.stats()
    context["city_cards"] = data_service.city_cards()
    context["category_cards"] = data_service.category_cards()
    context["popular"] = data_service.popular_places(6)
    return templates.TemplateResponse(request=request, name="index.html", context=context)


@app.get("/places", response_class=HTMLResponse)
def places_page(
    request: Request,
    city: str = "",
    category: str = "",
    max_price: str = "",
    free: bool = False,
    online: bool = False,
    min_rating: float = 0,
    sort: str = "rating",
):
    city = city.strip()
    category = category.strip()

    max_price_value = None
    if max_price.strip().isdigit():
        max_price_value = int(max_price)

    result = data_service.filter_places(
        city=city,
        category=category,
        max_price=max_price_value,
        free=free,
        online=online,
        min_rating=min_rating,
        sort=sort,
    )
    total_count = len(result)
    shown = result.head(120)

    context = common_context("places")
    context["places"] = data_service.records(shown)
    context["total_count"] = total_count
    context["shown_count"] = len(shown)
    context["is_truncated"] = total_count > len(shown)
    context["filters"] = {
        "city": city,
        "category": category,
        "max_price": max_price_value,
        "free": free,
        "online": online,
        "min_rating": min_rating,
        "sort": sort,
    }
    return templates.TemplateResponse(request=request, name="places.html", context=context)


@app.get("/places/{place_id}", response_class=HTMLResponse)
def place_page(request: Request, place_id: str):
    place = data_service.get_place(place_id)
    if place is None:
        raise HTTPException(404, "Место не найдено")

    context = common_context("place")
    context["place"] = place
    context["similar"] = data_service.similar_places(place, 3)
    return templates.TemplateResponse(request=request, name="place.html", context=context)


@app.post("/plan/add/{place_id}")
def plan_add(place_id: str):
    place = data_service.get_place(place_id)
    if place is None:
        raise HTTPException(404, "Место не найдено")
    storage.add_to_plan(place_id)
    return RedirectResponse("/plan", status_code=303)


@app.post("/plan/remove/{place_id}")
def plan_remove(place_id: str):
    storage.remove_from_plan(place_id)
    return RedirectResponse("/plan", status_code=303)


@app.get("/plan", response_class=HTMLResponse)
def plan_page(request: Request):
    plan_places = data_service.get_places(storage.get_plan_ids())
    total_minutes = 0
    total_price = 0
    for place in plan_places:
        total_minutes = total_minutes + place["avg_visit_minutes"]
        total_price = total_price + place["price_rub"]

    context = common_context("plan")
    context["places"] = plan_places
    context["total_minutes"] = total_minutes
    context["total_hours"] = total_minutes // 60
    context["left_minutes"] = total_minutes % 60
    context["total_price"] = total_price
    return templates.TemplateResponse(request=request, name="plan.html", context=context)


@app.exception_handler(StarletteHTTPException)
async def handle_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        context = common_context("404")
        context["detail"] = exc.detail
        return templates.TemplateResponse(
            request=request,
            name="404.html",
            context=context,
            status_code=404,
        )
    return await http_exception_handler(request, exc)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8080)
