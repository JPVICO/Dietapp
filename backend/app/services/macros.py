"""Pure functions that compute macros from meal items + foods."""

import math
from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from .. import models, schemas


def item_macros(item: models.MealItem) -> schemas.MealItemOut:
    f = item.food
    scale = item.grams / 100.0
    return schemas.MealItemOut(
        id=item.id,
        menu_id=item.menu_id,
        meal_type=item.meal_type,
        position=item.position,
        food_id=item.food_id,
        food_name=f.name,
        grams=item.grams,
        kcal=round(f.kcal * scale, 1),
        protein_g=round(f.protein_g * scale, 2),
        carb_g=round(f.carb_g * scale, 2),
        fat_g=round(f.fat_g * scale, 2),
        fiber_g=round(f.fiber_g * scale, 2),
        note=item.note,
    )


def empty_totals() -> schemas.MacroTotals:
    return schemas.MacroTotals(kcal=0, protein_g=0, carb_g=0, fat_g=0, fiber_g=0)


def add(a: schemas.MacroTotals, b: schemas.MacroTotals | schemas.MealItemOut) -> schemas.MacroTotals:
    return schemas.MacroTotals(
        kcal=round(a.kcal + b.kcal, 1),
        protein_g=round(a.protein_g + b.protein_g, 2),
        carb_g=round(a.carb_g + b.carb_g, 2),
        fat_g=round(a.fat_g + b.fat_g, 2),
        fiber_g=round(a.fiber_g + b.fiber_g, 2),
    )


MEAL_ORDER = [
    "DESAYUNO", "MEDIA_MANANA", "ALMUERZO", "MEDIA_TARDE", "POST_ENTRENO", "CENA",
]


def menu_with_macros(menu: models.Menu) -> schemas.MenuOut:
    by_meal: dict[str, list[schemas.MealItemOut]] = defaultdict(list)
    for it in menu.items:
        by_meal[it.meal_type].append(item_macros(it))

    groups: list[schemas.MenuMealGroup] = []
    total = empty_totals()
    for meal_type in MEAL_ORDER:
        items = sorted(by_meal.get(meal_type, []), key=lambda x: x.position)
        meal_total = empty_totals()
        for it in items:
            meal_total = add(meal_total, it)
        groups.append(schemas.MenuMealGroup(meal_type=meal_type, items=items, totals=meal_total))
        total = add(total, meal_total)

    return schemas.MenuOut(
        id=menu.id, code=menu.code, name=menu.name, description=menu.description,
        meals=groups, totals=total,
    )


def menu_totals_dict(db: Session) -> dict[int, schemas.MacroTotals]:
    """Returns {menu_id: totals} for fast week computation."""
    out: dict[int, schemas.MacroTotals] = {}
    for m in db.query(models.Menu).all():
        out[m.id] = menu_with_macros(m).totals
    return out


def round_purchase(grams: float, unit: str = "g", buffer: float = 1.10) -> tuple[float, str]:
    """Round up to practical purchase units, with a 10% buffer for trimming.

    - <500g  → round to nearest 50g
    - 500–999g → round to nearest 100g
    - ≥1000g → round to nearest 100g, expressed in kg
    """
    grams = grams * buffer
    if grams >= 1000:
        kg = math.ceil(grams / 100) / 10  # 100g increments → 1 decimal in kg
        return (kg, "kg")
    if grams >= 500:
        return (math.ceil(grams / 100) * 100, unit)
    return (math.ceil(grams / 50) * 50, unit)


def build_shopping_list(db: Session) -> schemas.ShoppingListOut:
    """Aggregate grams of every food across the assigned week."""
    week = db.query(models.WeekDay).order_by(models.WeekDay.day_of_week).all()
    menus = {m.id: m for m in db.query(models.Menu).all()}

    grams_by_food: dict[int, float] = defaultdict(float)
    uses_by_food: dict[int, int] = defaultdict(int)
    food_seen: dict[int, models.Food] = {}

    for day in week:
        menu = menus.get(day.menu_id)
        if not menu:
            continue
        for it in menu.items:
            grams_by_food[it.food_id] += it.grams
            uses_by_food[it.food_id] += 1
            food_seen[it.food_id] = it.food

    items: list[schemas.ShoppingItem] = []
    for food_id, grams in grams_by_food.items():
        food = food_seen[food_id]
        rounded, unit = round_purchase(grams, food.purchase_unit)
        items.append(schemas.ShoppingItem(
            food_id=food_id, name=food.name, category=food.category,
            total_grams=round(grams, 1), rounded_amount=rounded, unit=unit,
            used_in_meals=uses_by_food[food_id],
        ))

    items.sort(key=lambda x: (x.category, -x.total_grams))
    cats: dict[str, list[schemas.ShoppingItem]] = defaultdict(list)
    for it in items:
        cats[it.category].append(it)

    return schemas.ShoppingListOut(
        items=items, categories=dict(cats),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
