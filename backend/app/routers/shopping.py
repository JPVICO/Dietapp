from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import schemas
from ..db import get_db
from ..services.macros import build_shopping_list

router = APIRouter(prefix="/api/shopping-list", tags=["shopping"])


@router.get("", response_model=schemas.ShoppingListOut)
def get_shopping(db: Session = Depends(get_db)):
    return build_shopping_list(db)
