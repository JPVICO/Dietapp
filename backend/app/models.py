"""SQLAlchemy 2.0 models. Single-tenant: one Profile, one set of Menus, one Schedule."""

from datetime import datetime
from enum import StrEnum
from sqlalchemy import (
    String, Integer, Float, ForeignKey, DateTime, UniqueConstraint, Index, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class MealType(StrEnum):
    DESAYUNO = "DESAYUNO"
    MEDIA_MANANA = "MEDIA_MANANA"
    ALMUERZO = "ALMUERZO"
    MEDIA_TARDE = "MEDIA_TARDE"
    POST_ENTRENO = "POST_ENTRENO"
    CENA = "CENA"


class MenuCode(StrEnum):
    A = "A"
    B = "B"


class Profile(Base):
    """Singleton — there's only ever one row (id=1)."""

    __tablename__ = "profile"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    name: Mapped[str] = mapped_column(String(120), default="Juan")
    age: Mapped[int] = mapped_column(Integer, default=41)
    sex: Mapped[str] = mapped_column(String(10), default="M")
    height_cm: Mapped[float] = mapped_column(Float, default=179.0)
    weight_kg: Mapped[float] = mapped_column(Float, default=101.0)
    activity_factor: Mapped[float] = mapped_column(Float, default=1.55)
    goal: Mapped[str] = mapped_column(String(40), default="fat_loss")
    deficit_kcal: Mapped[int] = mapped_column(Integer, default=550)
    # macro targets (override of BMR-based calc)
    calorie_target: Mapped[int] = mapped_column(Integer, default=2400)
    protein_target_g: Mapped[int] = mapped_column(Integer, default=200)
    carb_target_g: Mapped[int] = mapped_column(Integer, default=200)
    fat_target_g: Mapped[int] = mapped_column(Integer, default=90)
    fiber_target_g: Mapped[int] = mapped_column(Integer, default=38)
    water_target_ml: Mapped[int] = mapped_column(Integer, default=3500)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(),
                                                 onupdate=func.now())


class Food(Base):
    """Master food database (per 100 g)."""

    __tablename__ = "food"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    category: Mapped[str] = mapped_column(String(40), index=True)
    kcal: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float)
    carb_g: Mapped[float] = mapped_column(Float)
    fat_g: Mapped[float] = mapped_column(Float)
    fiber_g: Mapped[float] = mapped_column(Float, default=0.0)
    purchase_unit: Mapped[str] = mapped_column(String(20), default="g")  # "g" or "ml"
    notes: Mapped[str | None] = mapped_column(String(200), nullable=True)


class Menu(Base):
    """Menu A and Menu B (and possibly more later)."""

    __tablename__ = "menu"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(2), unique=True)  # 'A' or 'B'
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(String(400), nullable=True)
    items: Mapped[list["MealItem"]] = relationship(
        back_populates="menu", cascade="all, delete-orphan", order_by="MealItem.position"
    )


class MealItem(Base):
    """An ingredient line inside a meal slot of a menu."""

    __tablename__ = "meal_item"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    menu_id: Mapped[int] = mapped_column(ForeignKey("menu.id", ondelete="CASCADE"), index=True)
    meal_type: Mapped[str] = mapped_column(String(20), index=True)
    position: Mapped[int] = mapped_column(Integer, default=0)
    food_id: Mapped[int] = mapped_column(ForeignKey("food.id"))
    grams: Mapped[float] = mapped_column(Float)
    note: Mapped[str | None] = mapped_column(String(200), nullable=True)

    menu: Mapped["Menu"] = relationship(back_populates="items")
    food: Mapped["Food"] = relationship()

    __table_args__ = (Index("ix_meal_item_menu_meal_pos", "menu_id", "meal_type", "position"),)


class WeekDay(Base):
    """Maps day of week (1=Mon … 7=Sun) → Menu (A or B)."""

    __tablename__ = "week_day"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    day_of_week: Mapped[int] = mapped_column(Integer, unique=True)  # 1..7
    menu_id: Mapped[int] = mapped_column(ForeignKey("menu.id"))
    label: Mapped[str] = mapped_column(String(20))  # "Lunes", "Martes", ...
