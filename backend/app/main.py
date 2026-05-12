from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import foods, menus, profile, schedule, shopping
from .seed import init_db, seed_if_empty

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if settings.auto_seed:
        seed_if_empty()
    yield


app = FastAPI(
    title="Nutrición API",
    version="0.1.0",
    description="Personal meal planner — Menu A/B + auto shopping list.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile.router)
app.include_router(foods.router)
app.include_router(menus.router)
app.include_router(schedule.router)
app.include_router(shopping.router)


@app.get("/")
def root():
    return {"name": "Nutrición API", "version": "0.1.0", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
