"""Seed the database with Argentine + Mediterranean foods and the starter Menu A / B."""

from sqlalchemy.orm import Session

from . import models
from .db import SessionLocal, engine, Base

# Per 100 g: (name, category, kcal, protein, carb, fat, fiber)
FOODS: list[tuple[str, str, float, float, float, float, float]] = [
    # Aceites & grasas
    ("ACEITE DE OLIVA",        "ACEITES",       884, 0,   0,    100,  0),
    ("ACEITE DE GIRASOL",      "ACEITES",       884, 0,   0,    100,  0),
    ("MANTECA",                "ACEITES",       717, 0.9, 0.1,  81,   0),
    ("MANTECA DE ALMENDRAS",   "ACEITES",       614, 21,  19,   56,   10),
    # Cereales y panes
    ("AVENA",                  "CEREALES",      379, 13,  68,   7,    10),
    ("ARROZ INTEGRAL",         "CEREALES",      357, 7.1, 76.8, 1.9,  3.5),
    ("ARROZ BLANCO",           "CEREALES",      360, 6.7, 78.9, 0.7,  1),
    ("QUINOA SECA",            "CEREALES",      368, 14,  64,   6,    7),
    ("QUINOA COCIDA",          "CEREALES",      120, 4.4, 21,   1.9,  2.8),
    ("PASTA INTEGRAL SECA",    "CEREALES",      350, 13,  72,   2,    8),
    ("COUSCOUS INTEGRAL",      "CEREALES",      376, 13,  73,   1,    6),
    ("PAN INTEGRAL",           "CEREALES",      250, 13,  41,   4,    6),
    ("TORTILLA INTEGRAL",      "CEREALES",      283, 9,   47,   6,    3),
    ("PITA INTEGRAL",          "CEREALES",      275, 10,  55,   3,    6),
    ("GRANOLA SIN AZUCAR",     "CEREALES",      450, 10,  65,   16,   8),
    # Legumbres
    ("LENTEJAS COCIDAS",       "LEGUMBRES",     116, 9,   20,   0.4,  8),
    ("GARBANZOS COCIDOS",      "LEGUMBRES",     164, 9,   27,   2.6,  8),
    ("POROTOS BLANCOS COCIDOS","LEGUMBRES",     124, 9,   23,   0.5,  6),
    ("POROTOS NEGROS COCIDOS", "LEGUMBRES",     130, 9,   24,   0.5,  9),
    ("HUMMUS",                 "LEGUMBRES",     220, 6,   20,   13,   6),
    # Carnes rojas (Argentina-style cuts)
    ("BIFE DE LOMO",           "CARNES",        148, 21,  0,    6.5,  0),
    ("LOMO MAGRO",             "CARNES",        148, 21,  0,    6.5,  0),
    ("BIFE DE CHORIZO MAGRO",  "CARNES",        160, 22,  0,    8,    0),
    ("VACIO MAGRO",            "CARNES",        175, 22,  0,    9,    0),
    ("ENTRAÑA",                "CARNES",        220, 22,  0,    14,   0),
    ("PECETO",                 "CARNES",        140, 22,  0,    5,    0),
    ("CUADRIL MAGRO",          "CARNES",        158, 21,  0,    7.5,  0),
    ("CARNE PICADA MAGRA",     "CARNES",        185, 27,  0,    8,    0),
    # Aves
    ("PECHUGA DE POLLO CRUDA", "AVES",          110, 23,  0,    2,    0),
    ("PECHUGA POLLO COCIDA",   "AVES",          165, 31,  0,    3.6,  0),
    ("MUSLO DE POLLO COCIDO",  "AVES",          210, 26,  0,    11,   0),
    ("PAVO PECHUGA",           "AVES",          104, 20,  0,    1.7,  0),
    # Embutidos
    ("JAMON CRUDO",            "EMBUTIDOS",     250, 30,  0.5,  15,   0),
    ("JAMON COCIDO",           "EMBUTIDOS",     105, 18,  1,    3,    0),
    ("CHORIZO PARRILLERO",     "EMBUTIDOS",     400, 17,  1,    36,   0),
    # Pescados
    ("SALMON COCIDO",          "PESCADOS",      206, 22,  0,    13,   0),
    ("BACALAO",                "PESCADOS",      105, 23,  0,    0.9,  0),
    ("SARDINAS EN ACEITE",     "PESCADOS",      208, 25,  0,    11,   0),
    ("ATUN EN ACEITE",         "PESCADOS",      186, 26,  0,    8,    0),
    # Huevos
    ("HUEVO ENTERO",           "HUEVOS",        155, 13,  1.1,  11,   0),
    ("CLARA DE HUEVO",         "HUEVOS",        52,  11,  0.7,  0.2,  0),
    # Lácteos
    ("YOGUR GRIEGO 0%",        "LACTEOS",       59,  10,  3.6,  0.4,  0),
    ("LECHE DESCREMADA",       "LACTEOS",       35,  3.4, 5,    0.2,  0),
    ("QUESO FETA",             "LACTEOS",       264, 14,  4,    21,   0),
    ("QUESO MAR DEL PLATA",    "LACTEOS",       400, 29,  0,    31,   0),
    ("QUESO MOZZARELLA",       "LACTEOS",       280, 22,  2,    22,   0),
    ("QUESO PARMESANO",        "LACTEOS",       415, 38,  4,    28,   0),
    ("QUESO PORT SALUT",       "LACTEOS",       370, 20,  3,    31,   0),
    ("QUESO CREMA LIGHT",      "LACTEOS",       120, 9,   4,    8,    0),
    ("RICOTA",                 "LACTEOS",       170, 11,  3,    13,   0),
    ("PROTEINA WHEY",          "LACTEOS",       370, 80,  7,    3,    0),
    # Verduras
    ("PAPA",                   "VEGETALES",     87,  1.9, 20,   0.1,  2),
    ("BATATA",                 "VEGETALES",     90,  2,   21,   0.1,  3),
    ("ZUCCHINI",               "VEGETALES",     17,  1.2, 3,    0.3,  1),
    ("MORRON ROJO",            "VEGETALES",     31,  1,   6,    0.3,  2),
    ("MORRON VERDE",           "VEGETALES",     20,  0.9, 4.6,  0.2,  1.7),
    ("CEBOLLA",                "VEGETALES",     40,  1.1, 9,    0.1,  1.7),
    ("CEBOLLA MORADA",         "VEGETALES",     40,  1.1, 9,    0.1,  2),
    ("AJO",                    "VEGETALES",     149, 6,   33,   0.5,  2),
    ("TOMATE",                 "VEGETALES",     18,  0.9, 4,    0.2,  1.2),
    ("TOMATE CHERRY",          "VEGETALES",     18,  0.9, 4,    0.2,  1.2),
    ("TOMATE TRITURADO",       "VEGETALES",     30,  1.5, 7,    0.2,  2),
    ("PEPINO",                 "VEGETALES",     16,  0.7, 3.6,  0.1,  0.5),
    ("ESPINACA",               "VEGETALES",     23,  2.9, 3.6,  0.4,  2.2),
    ("RUCULA",                 "VEGETALES",     25,  2.6, 3.7,  0.7,  1.6),
    ("LECHUGA",                "VEGETALES",     15,  1.4, 3,    0.2,  1.3),
    ("BROCOLI",                "VEGETALES",     34,  2.8, 7,    0.4,  2.6),
    ("COLIFLOR",               "VEGETALES",     25,  2,   5,    0.3,  2),
    ("ESPARRAGOS",             "VEGETALES",     20,  2.2, 3.9,  0.1,  2.1),
    ("ZANAHORIA",              "VEGETALES",     41,  0.9, 10,   0.2,  2.8),
    ("APIO",                   "VEGETALES",     16,  0.7, 3,    0.2,  1.6),
    ("CHAMPIGNONES",           "VEGETALES",     22,  3.1, 3.3,  0.3,  1),
    ("ACELGA",                 "VEGETALES",     29,  2.1, 5.5,  0.5,  2),
    ("PALTA",                  "VEGETALES",     160, 2,   9,    15,   7),
    # Frutas
    ("MANZANA",                "FRUTAS",        52,  0.3, 14,   0.2,  2.4),
    ("BANANA",                 "FRUTAS",        89,  1.1, 23,   0.3,  2.6),
    ("PERA",                   "FRUTAS",        57,  0.4, 15,   0.1,  3.1),
    ("NARANJA",                "FRUTAS",        47,  0.9, 12,   0.1,  2.4),
    ("KIWI",                   "FRUTAS",        61,  1.1, 15,   0.5,  3),
    ("DURAZNO",                "FRUTAS",        39,  0.9, 10,   0.2,  1.5),
    ("UVA",                    "FRUTAS",        69,  0.7, 18,   0.2,  0.9),
    ("MELON",                  "FRUTAS",        34,  0.8, 8,    0.2,  0.9),
    ("SANDIA",                 "FRUTAS",        30,  0.6, 8,    0.2,  0.4),
    ("ARANDANOS",              "FRUTAS",        57,  0.7, 14,   0.3,  2.4),
    ("FRUTILLAS",              "FRUTAS",        32,  0.7, 7.7,  0.3,  2),
    ("FRAMBUESAS",             "FRUTAS",        52,  1.2, 12,   0.7,  6.5),
    ("CEREZAS",                "FRUTAS",        63,  1.1, 16,   0.2,  2.1),
    ("PIÑA",                   "FRUTAS",        50,  0.5, 13,   0.1,  1.4),
    # Frutos secos & semillas
    ("ALMENDRAS",              "FRUTOS SECOS",  579, 21,  22,   50,   12.5),
    ("NUECES",                 "FRUTOS SECOS",  654, 15,  14,   65,   6.7),
    ("PISTACHOS",              "FRUTOS SECOS",  560, 20,  28,   45,   10),
    ("SEMILLAS DE CHIA",       "SEMILLAS",      486, 17,  42,   31,   34),
    ("LINO MOLIDO",            "SEMILLAS",      534, 18,  29,   42,   27),
    ("SEMILLAS DE ZAPALLO",    "SEMILLAS",      559, 30,  11,   49,   6),
    # Condimentos
    ("MIEL",                   "ENDULZANTES",   304, 0.3, 82,   0,    0),
    ("ACEITUNAS NEGRAS",       "CONDIMENTOS",   115, 0.8, 6,    11,   3),
    ("CHIMICHURRI",            "CONDIMENTOS",   450, 1,   4,    50,   2),
    # Bebidas
    ("CAFE",                   "BEBIDAS",       2,   0.2, 0.3,  0,    0),
    ("TE",                     "BEBIDAS",       0,   0.1, 0.3,  0,    0),
]

# Menu A — gym day (chicken bowls + bife de lomo)
MENU_A: dict[str, list[tuple[str, float]]] = {
    "DESAYUNO": [
        ("YOGUR GRIEGO 0%", 250),
        ("PROTEINA WHEY", 30),
        ("GRANOLA SIN AZUCAR", 25),
        ("ARANDANOS", 50),
        ("FRUTILLAS", 50),
        ("NUECES", 15),
        ("MIEL", 5),
    ],
    "MEDIA_MANANA": [("CAFE", 200)],
    "ALMUERZO": [
        ("PECHUGA POLLO COCIDA", 180),
        ("QUINOA COCIDA", 180),
        ("ZUCCHINI", 50),
        ("MORRON ROJO", 50),
        ("CEBOLLA", 30),
        ("TOMATE CHERRY", 100),
        ("QUESO FETA", 30),
        ("ACEITUNAS NEGRAS", 10),
        ("ACEITE DE OLIVA", 10),
    ],
    "MEDIA_TARDE": [
        ("MANZANA", 180),
        ("MANTECA DE ALMENDRAS", 15),
        ("HUEVO ENTERO", 50),
    ],
    "POST_ENTRENO": [],
    "CENA": [
        ("BIFE DE LOMO", 200),
        ("PAPA", 200),
        ("ACEITE DE OLIVA", 5),
        ("BROCOLI", 200),
        ("ACEITE DE OLIVA", 5),
        ("CHIMICHURRI", 20),
    ],
}

# Menu B — padel / non-gym day (oats + meatballs)
MENU_B: dict[str, list[tuple[str, float]]] = {
    "DESAYUNO": [
        ("AVENA", 50),
        ("PROTEINA WHEY", 30),
        ("LECHE DESCREMADA", 150),
        ("SEMILLAS DE CHIA", 10),
        ("ARANDANOS", 80),
        ("MANTECA DE ALMENDRAS", 10),
    ],
    "MEDIA_MANANA": [("CAFE", 200)],
    "ALMUERZO": [
        ("PECHUGA POLLO COCIDA", 180),
        ("GARBANZOS COCIDOS", 150),
        ("PEPINO", 150),
        ("TOMATE CHERRY", 120),
        ("CEBOLLA MORADA", 50),
        ("QUESO FETA", 30),
        ("ACEITUNAS NEGRAS", 10),
        ("ACEITE DE OLIVA", 5),
    ],
    "MEDIA_TARDE": [
        ("YOGUR GRIEGO 0%", 200),
        ("NUECES", 15),
        ("FRUTILLAS", 50),
        ("ARANDANOS", 50),
        ("MIEL", 3),
    ],
    "POST_ENTRENO": [],
    "CENA": [
        ("CARNE PICADA MAGRA", 140),
        ("ZUCCHINI", 80),
        ("HUEVO ENTERO", 50),
        ("TOMATE TRITURADO", 200),
        ("PASTA INTEGRAL SECA", 70),
        ("QUESO PARMESANO", 30),
        ("ACEITE DE OLIVA", 5),
    ],
}

DAY_LABELS_ES = {1: "Lunes", 2: "Martes", 3: "Miércoles", 4: "Jueves",
                 5: "Viernes", 6: "Sábado", 7: "Domingo"}

# Default rotation: Mon/Wed/Fri/Sun = A (4 days), Tue/Thu/Sat = B (3 days)
DEFAULT_ROTATION = {1: "A", 2: "B", 3: "A", 4: "B", 5: "A", 6: "B", 7: "A"}


def init_db():
    """Create tables (idempotent)."""
    Base.metadata.create_all(bind=engine)


def seed_if_empty():
    """Seed foods, menus, and schedule if the DB is empty."""
    db: Session = SessionLocal()
    try:
        if not db.get(models.Profile, 1):
            db.add(models.Profile(id=1))
            db.commit()

        if db.query(models.Food).count() == 0:
            for n, c, k, p, ch, f, fi in FOODS:
                db.add(models.Food(name=n, category=c, kcal=k,
                                   protein_g=p, carb_g=ch, fat_g=f, fiber_g=fi))
            db.commit()

        food_by_name = {f.name: f for f in db.query(models.Food).all()}

        if db.query(models.Menu).count() == 0:
            menu_a = models.Menu(code="A", name="Día A — Gimnasio (lomo + bowl de pollo)")
            menu_b = models.Menu(code="B", name="Día B — Padel / Cardio (avena + albóndigas)")
            db.add_all([menu_a, menu_b])
            db.flush()
            for menu, data in [(menu_a, MENU_A), (menu_b, MENU_B)]:
                for meal_type, items in data.items():
                    for pos, (food_name, grams) in enumerate(items):
                        food = food_by_name.get(food_name)
                        if not food:
                            continue
                        db.add(models.MealItem(
                            menu_id=menu.id, meal_type=meal_type,
                            position=pos, food_id=food.id, grams=grams,
                        ))
            db.commit()

        if db.query(models.WeekDay).count() == 0:
            menus = {m.code: m for m in db.query(models.Menu).all()}
            for dow, code in DEFAULT_ROTATION.items():
                db.add(models.WeekDay(
                    day_of_week=dow, label=DAY_LABELS_ES[dow],
                    menu_id=menus[code].id,
                ))
            db.commit()
    finally:
        db.close()
