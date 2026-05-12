"""Pydantic schemas — request/response shapes."""

from pydantic import BaseModel, ConfigDict, Field


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Profile ----------
class ProfileOut(ORM):
    id: int
    name: str
    age: int
    sex: str
    height_cm: float
    weight_kg: float
    activity_factor: float
    goal: str
    deficit_kcal: int
    calorie_target: int
    protein_target_g: int
    carb_target_g: int
    fat_target_g: int
    fiber_target_g: int
    water_target_ml: int


class ProfileIn(BaseModel):
    name: str | None = None
    age: int | None = None
    sex: str | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    activity_factor: float | None = None
    goal: str | None = None
    deficit_kcal: int | None = None
    calorie_target: int | None = None
    protein_target_g: int | None = None
    carb_target_g: int | None = None
    fat_target_g: int | None = None
    fiber_target_g: int | None = None
    water_target_ml: int | None = None


# ---------- Food ----------
class FoodOut(ORM):
    id: int
    name: str
    category: str
    kcal: float
    protein_g: float
    carb_g: float
    fat_g: float
    fiber_g: float
    purchase_unit: str
    notes: str | None = None


class FoodIn(BaseModel):
    name: str
    category: str
    kcal: float = Field(ge=0)
    protein_g: float = Field(ge=0)
    carb_g: float = Field(ge=0)
    fat_g: float = Field(ge=0)
    fiber_g: float = Field(ge=0, default=0)
    purchase_unit: str = "g"
    notes: str | None = None


# ---------- Meal items ----------
class MealItemOut(ORM):
    id: int
    menu_id: int
    meal_type: str
    position: int
    food_id: int
    food_name: str
    grams: float
    kcal: float
    protein_g: float
    carb_g: float
    fat_g: float
    fiber_g: float
    note: str | None = None


class MealItemIn(BaseModel):
    meal_type: str
    food_id: int
    grams: float = Field(gt=0)
    position: int = 0
    note: str | None = None


# ---------- Menu ----------
class MacroTotals(BaseModel):
    kcal: float
    protein_g: float
    carb_g: float
    fat_g: float
    fiber_g: float


class MenuMealGroup(BaseModel):
    meal_type: str
    items: list[MealItemOut]
    totals: MacroTotals


class MenuOut(ORM):
    id: int
    code: str
    name: str
    description: str | None = None
    meals: list[MenuMealGroup]
    totals: MacroTotals


class MenuPatch(BaseModel):
    name: str | None = None
    description: str | None = None


# ---------- Week schedule ----------
class WeekDayOut(ORM):
    id: int
    day_of_week: int
    label: str
    menu_id: int
    menu_code: str
    totals: MacroTotals


class WeekDayIn(BaseModel):
    menu_id: int


class WeekOut(BaseModel):
    days: list[WeekDayOut]
    weekly_average: MacroTotals
    target: MacroTotals


# ---------- Shopping list ----------
class ShoppingItem(BaseModel):
    food_id: int
    name: str
    category: str
    total_grams: float
    rounded_amount: float
    unit: str  # "g" or "kg"
    used_in_meals: int


class ShoppingListOut(BaseModel):
    items: list[ShoppingItem]
    categories: dict[str, list[ShoppingItem]]
    generated_at: str
