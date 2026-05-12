from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db

router = APIRouter(prefix="/api/profile", tags=["profile"])


def _ensure_profile(db: Session) -> models.Profile:
    p = db.get(models.Profile, 1)
    if not p:
        p = models.Profile(id=1)
        db.add(p)
        db.commit()
        db.refresh(p)
    return p


@router.get("", response_model=schemas.ProfileOut)
def get_profile(db: Session = Depends(get_db)):
    return _ensure_profile(db)


@router.put("", response_model=schemas.ProfileOut)
def update_profile(payload: schemas.ProfileIn, db: Session = Depends(get_db)):
    p = _ensure_profile(db)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    db.commit()
    db.refresh(p)
    return p


@router.post("/recalculate", response_model=schemas.ProfileOut)
def recalculate(db: Session = Depends(get_db)):
    """Recompute calorie + macro targets from BMR/TDEE/deficit."""
    p = _ensure_profile(db)
    bmr = 10 * p.weight_kg + 6.25 * p.height_cm - 5 * p.age + (5 if p.sex == "M" else -161)
    tdee = bmr * p.activity_factor
    cal = int(round(tdee - p.deficit_kcal if p.goal == "fat_loss" else tdee))
    protein = int(round(p.weight_kg * 2.0))
    fat = int(round(p.weight_kg * 0.9))
    carb = max(0, int(round((cal - (protein * 4) - (fat * 9)) / 4)))
    fiber = int(round(cal * 14 / 1000))
    water = int(round(p.weight_kg * 35))

    p.calorie_target = cal
    p.protein_target_g = protein
    p.fat_target_g = fat
    p.carb_target_g = carb
    p.fiber_target_g = fiber
    p.water_target_ml = water
    db.commit()
    db.refresh(p)
    return p
