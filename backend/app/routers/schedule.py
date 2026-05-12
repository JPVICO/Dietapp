from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..services.macros import empty_totals, menu_totals_dict

router = APIRouter(prefix="/api/schedule", tags=["schedule"])

DAY_LABELS_ES = {1: "Lunes", 2: "Martes", 3: "Miércoles", 4: "Jueves",
                 5: "Viernes", 6: "Sábado", 7: "Domingo"}


@router.get("", response_model=schemas.WeekOut)
def get_schedule(db: Session = Depends(get_db)):
    days = db.query(models.WeekDay).order_by(models.WeekDay.day_of_week).all()
    menus = {m.id: m for m in db.query(models.Menu).all()}
    totals = menu_totals_dict(db)

    out_days = []
    sum_t = empty_totals()
    for d in days:
        m = menus[d.menu_id]
        t = totals[d.menu_id]
        out_days.append(schemas.WeekDayOut(
            id=d.id, day_of_week=d.day_of_week, label=d.label,
            menu_id=d.menu_id, menu_code=m.code, totals=t,
        ))
        sum_t = schemas.MacroTotals(
            kcal=sum_t.kcal + t.kcal,
            protein_g=sum_t.protein_g + t.protein_g,
            carb_g=sum_t.carb_g + t.carb_g,
            fat_g=sum_t.fat_g + t.fat_g,
            fiber_g=sum_t.fiber_g + t.fiber_g,
        )
    n = max(1, len(out_days))
    weekly_avg = schemas.MacroTotals(
        kcal=round(sum_t.kcal / n, 1),
        protein_g=round(sum_t.protein_g / n, 1),
        carb_g=round(sum_t.carb_g / n, 1),
        fat_g=round(sum_t.fat_g / n, 1),
        fiber_g=round(sum_t.fiber_g / n, 1),
    )
    p = db.get(models.Profile, 1)
    target = schemas.MacroTotals(
        kcal=p.calorie_target if p else 2400,
        protein_g=p.protein_target_g if p else 200,
        carb_g=p.carb_target_g if p else 200,
        fat_g=p.fat_target_g if p else 90,
        fiber_g=p.fiber_target_g if p else 38,
    )
    return schemas.WeekOut(days=out_days, weekly_average=weekly_avg, target=target)


@router.put("/{day_of_week}", response_model=schemas.WeekDayOut)
def set_day_menu(day_of_week: int, payload: schemas.WeekDayIn, db: Session = Depends(get_db)):
    if not 1 <= day_of_week <= 7:
        raise HTTPException(400, "day_of_week must be 1..7")
    d = db.query(models.WeekDay).filter_by(day_of_week=day_of_week).first()
    if not d:
        d = models.WeekDay(day_of_week=day_of_week, label=DAY_LABELS_ES[day_of_week],
                           menu_id=payload.menu_id)
        db.add(d)
    else:
        d.menu_id = payload.menu_id
    db.commit()
    db.refresh(d)
    m = db.get(models.Menu, d.menu_id)
    totals = menu_totals_dict(db)[d.menu_id]
    return schemas.WeekDayOut(
        id=d.id, day_of_week=d.day_of_week, label=d.label,
        menu_id=d.menu_id, menu_code=m.code, totals=totals,
    )
