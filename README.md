# Nutrición App

Personal meal planner — Next.js frontend on Vercel, FastAPI backend on Railway, Postgres for storage. Single-tenant, Spanish UI, pre-loaded with an Argentine + Mediterranean fat-loss plan.

```
┌─────────────────────────────┐      HTTPS      ┌─────────────────────────────┐
│   Frontend (Vercel)         │ ──────────────► │   Backend (Railway)         │
│   Next.js 14 + Tailwind     │                 │   FastAPI + SQLAlchemy 2.0  │
│   SWR data fetching         │                 │   Postgres (Railway plugin) │
└─────────────────────────────┘                 └─────────────────────────────┘
```

## Repo layout

```
nutricion-app/
├── backend/                FastAPI service (deploys to Railway)
│   ├── app/
│   │   ├── main.py         FastAPI app + lifespan (seeds DB)
│   │   ├── db.py           SQLAlchemy engine + session
│   │   ├── models.py       Profile, Food, Menu, MealItem, WeekDay
│   │   ├── schemas.py      Pydantic v2 request/response shapes
│   │   ├── seed.py         ~80 Argentine + Mediterranean foods + Menu A/B
│   │   ├── routers/        profile · foods · menus · schedule · shopping
│   │   └── services/macros.py   Macro math + shopping-list aggregation
│   ├── alembic/            Schema migrations
│   ├── Dockerfile          Railway build target
│   ├── railway.toml        Healthcheck + restart policy
│   └── pyproject.toml
└── frontend/               Next.js 14 app (deploys to Vercel)
    ├── app/                Dashboard, menus, semana, compras, alimentos, perfil
    ├── components/         Navbar, MacroBar, FoodPicker
    ├── lib/                API client + types + utils
    └── package.json
```

## Local dev

### 1. Postgres
```bash
docker run -d --name nutri-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=nutricion \
  -p 5432:5432 postgres:16
```

### 2. Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env       # DATABASE_URL points at the docker pg
uvicorn app.main:app --reload --port 8000
```
The first boot auto-creates tables and seeds the food DB + Menus A/B + week schedule.
Open http://localhost:8000/docs for the live API.

### 3. Frontend
```bash
cd frontend
cp .env.local.example .env.local      # NEXT_PUBLIC_API_URL=http://localhost:8000
npm install
npm run dev
```
Open http://localhost:3000.

## Deploy

### Backend → Railway
1. `railway init` in `backend/` (or import the repo from the Railway dashboard).
2. Add the **Postgres** plugin to the project. Railway auto-injects `DATABASE_URL`.
3. Set env vars in the service:
   - `CORS_ORIGINS` = `https://<your-vercel-domain>.vercel.app`
   - `AUTO_SEED` = `true` for the first deploy, then flip to `false`
   - `ENVIRONMENT` = `production`
4. Railway picks up `Dockerfile` and `railway.toml` automatically. Health check at `/health`.
5. Note the public URL (e.g. `https://nutricion-api.up.railway.app`).

### Frontend → Vercel
1. Import the repo at vercel.com → choose the `frontend/` folder as the root.
2. Set env var: `NEXT_PUBLIC_API_URL` = the Railway URL from above.
3. Deploy. `vercel.json` ensures the Next.js framework preset is used.

## API surface

```
GET    /api/profile                       singleton profile + targets
PUT    /api/profile                       update profile
POST   /api/profile/recalculate           recompute targets from BMR/TDEE

GET    /api/foods?q=&category=            search food DB
POST   /api/foods                         add food
PUT    /api/foods/{id}                    update food
DELETE /api/foods/{id}                    delete food

GET    /api/menus                         list both menus with macros
GET    /api/menus/{id}                    one menu with grouped meals + totals
PATCH  /api/menus/{id}                    rename / description
POST   /api/menus/{id}/items              add meal item
PUT    /api/menus/{id}/items/{item_id}    edit grams / food / meal
DELETE /api/menus/{id}/items/{item_id}    remove

GET    /api/schedule                      7 days + weekly average + target
PUT    /api/schedule/{day_of_week}        assign menu to day (1=Mon … 7=Sun)

GET    /api/shopping-list                 aggregated grocery list w/ rounding
```

## Data model

- **Profile** (singleton, `id=1`) — biometrics + macro targets.
- **Food** — master DB, per 100 g basis (`name`, `category`, `kcal`, `protein_g`, `carb_g`, `fat_g`, `fiber_g`).
- **Menu** — two rows (`code='A'`, `code='B'`). Extensible to A/B/C/… later.
- **MealItem** — line in a menu's meal slot (`menu_id`, `meal_type`, `position`, `food_id`, `grams`).
- **WeekDay** — 7 rows mapping `day_of_week → menu_id`.

The macro math lives in `app/services/macros.py`. Meal items resolve through `food_id` so changing a food's macros instantly updates every menu using it.

## How it replaces the old Excel system

| Old `.xlsx`             | New web app                                    |
| ----------------------- | ---------------------------------------------- |
| `Informacion nutricional` sheet | `Alimentos` page — searchable, addable |
| `Plantilla` (192 rows)  | `Menús` page — pick from dropdown, no full list per meal |
| `Dieta Vale N`          | Menu A / Menu B — only two, edit live          |
| `Compras Vale N`        | `Lista de compras` — auto-aggregated + rounded |
| Manual day-by-day       | `Semana` page — assign A/B per day, live totals |
| Hardcoded targets       | `Perfil` — Mifflin-St Jeor + TDEE + deficit    |

## Roadmap (when you want them)

- Auth (Clerk or magic link) → multi-user
- Mobile-first PWA install
- History: weight log + 2-week adjustment protocol from the Word doc
- Train-day vs rest-day macro periodization
- Export menu → PDF, shopping list → WhatsApp/Notes
- AI assistant: "rebalance Menu B to add 20g protein without raising calories"
