from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db

router = APIRouter(prefix="/api/foods", tags=["foods"])


@router.get("", response_model=list[schemas.FoodOut])
def list_foods(
    q: str | None = Query(None, description="Search by name or category"),
    category: str | None = None,
    db: Session = Depends(get_db),
):
    stmt = db.query(models.Food)
    if category:
        stmt = stmt.filter(models.Food.category == category)
    if q:
        like = f"%{q.upper()}%"
        stmt = stmt.filter(or_(
            models.Food.name.ilike(like),
            models.Food.category.ilike(like),
        ))
    return stmt.order_by(models.Food.category, models.Food.name).all()


@router.post("", response_model=schemas.FoodOut, status_code=201)
def create_food(payload: schemas.FoodIn, db: Session = Depends(get_db)):
    if db.query(models.Food).filter_by(name=payload.name.upper()).first():
        raise HTTPException(409, "Food with that name already exists")
    f = models.Food(**payload.model_dump())
    f.name = f.name.upper()
    db.add(f)
    db.commit()
    db.refresh(f)
    return f


@router.put("/{food_id}", response_model=schemas.FoodOut)
def update_food(food_id: int, payload: schemas.FoodIn, db: Session = Depends(get_db)):
    f = db.get(models.Food, food_id)
    if not f:
        raise HTTPException(404, "Food not found")
    for k, v in payload.model_dump().items():
        setattr(f, k, v)
    f.name = f.name.upper()
    db.commit()
    db.refresh(f)
    return f


@router.delete("/{food_id}", status_code=204)
def delete_food(food_id: int, db: Session = Depends(get_db)):
    f = db.get(models.Food, food_id)
    if not f:
        raise HTTPException(404, "Food not found")
    db.delete(f)
    db.commit()
