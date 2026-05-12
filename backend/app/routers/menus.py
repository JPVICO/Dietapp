from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..services.macros import menu_with_macros

router = APIRouter(prefix="/api/menus", tags=["menus"])


@router.get("", response_model=list[schemas.MenuOut])
def list_menus(db: Session = Depends(get_db)):
    return [menu_with_macros(m) for m in db.query(models.Menu).order_by(models.Menu.code).all()]


@router.get("/{menu_id}", response_model=schemas.MenuOut)
def get_menu(menu_id: int, db: Session = Depends(get_db)):
    m = db.get(models.Menu, menu_id)
    if not m:
        raise HTTPException(404, "Menu not found")
    return menu_with_macros(m)


@router.patch("/{menu_id}", response_model=schemas.MenuOut)
def patch_menu(menu_id: int, payload: schemas.MenuPatch, db: Session = Depends(get_db)):
    m = db.get(models.Menu, menu_id)
    if not m:
        raise HTTPException(404, "Menu not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(m, k, v)
    db.commit()
    db.refresh(m)
    return menu_with_macros(m)


@router.post("/{menu_id}/items", response_model=schemas.MealItemOut, status_code=201)
def add_item(menu_id: int, payload: schemas.MealItemIn, db: Session = Depends(get_db)):
    m = db.get(models.Menu, menu_id)
    if not m:
        raise HTTPException(404, "Menu not found")
    f = db.get(models.Food, payload.food_id)
    if not f:
        raise HTTPException(404, "Food not found")
    if payload.meal_type not in [t.value for t in models.MealType]:
        raise HTTPException(400, "Invalid meal_type")
    it = models.MealItem(
        menu_id=menu_id, meal_type=payload.meal_type, food_id=payload.food_id,
        grams=payload.grams, position=payload.position, note=payload.note,
    )
    db.add(it)
    db.commit()
    db.refresh(it)
    from ..services.macros import item_macros
    return item_macros(it)


@router.put("/{menu_id}/items/{item_id}", response_model=schemas.MealItemOut)
def update_item(menu_id: int, item_id: int, payload: schemas.MealItemIn,
                db: Session = Depends(get_db)):
    it = db.get(models.MealItem, item_id)
    if not it or it.menu_id != menu_id:
        raise HTTPException(404, "Item not found")
    it.meal_type = payload.meal_type
    it.food_id = payload.food_id
    it.grams = payload.grams
    it.position = payload.position
    it.note = payload.note
    db.commit()
    db.refresh(it)
    from ..services.macros import item_macros
    return item_macros(it)


@router.delete("/{menu_id}/items/{item_id}", status_code=204)
def delete_item(menu_id: int, item_id: int, db: Session = Depends(get_db)):
    it = db.get(models.MealItem, item_id)
    if not it or it.menu_id != menu_id:
        raise HTTPException(404, "Item not found")
    db.delete(it)
    db.commit()
