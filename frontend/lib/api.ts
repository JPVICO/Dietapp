import type {
  Profile, Food, Menu, MealItem, WeekData, ShoppingList, MealType,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    cache: "no-store",
    ...init,
  });
  if (!r.ok) {
    const text = await r.text().catch(() => "");
    throw new Error(`${r.status} ${r.statusText}: ${text}`);
  }
  if (r.status === 204) return undefined as T;
  return r.json();
}

export const fetcher = (path: string) => req(path);

// Profile
export const getProfile = () => req<Profile>("/api/profile");
export const updateProfile = (p: Partial<Profile>) =>
  req<Profile>("/api/profile", { method: "PUT", body: JSON.stringify(p) });
export const recalculateProfile = () =>
  req<Profile>("/api/profile/recalculate", { method: "POST" });

// Foods
export const listFoods = (q?: string) =>
  req<Food[]>(`/api/foods${q ? `?q=${encodeURIComponent(q)}` : ""}`);
export const createFood = (f: Omit<Food, "id">) =>
  req<Food>("/api/foods", { method: "POST", body: JSON.stringify(f) });
export const updateFood = (id: number, f: Omit<Food, "id">) =>
  req<Food>(`/api/foods/${id}`, { method: "PUT", body: JSON.stringify(f) });
export const deleteFood = (id: number) =>
  req<void>(`/api/foods/${id}`, { method: "DELETE" });

// Menus
export const listMenus = () => req<Menu[]>("/api/menus");
export const getMenu = (id: number) => req<Menu>(`/api/menus/${id}`);
export const patchMenu = (id: number, body: { name?: string; description?: string }) =>
  req<Menu>(`/api/menus/${id}`, { method: "PATCH", body: JSON.stringify(body) });

export const addItem = (menuId: number, body: {
  meal_type: MealType; food_id: number; grams: number; position?: number; note?: string | null;
}) => req<MealItem>(`/api/menus/${menuId}/items`, { method: "POST", body: JSON.stringify(body) });

export const updateItem = (menuId: number, itemId: number, body: {
  meal_type: MealType; food_id: number; grams: number; position?: number; note?: string | null;
}) => req<MealItem>(`/api/menus/${menuId}/items/${itemId}`, { method: "PUT", body: JSON.stringify(body) });

export const deleteItem = (menuId: number, itemId: number) =>
  req<void>(`/api/menus/${menuId}/items/${itemId}`, { method: "DELETE" });

// Schedule
export const getSchedule = () => req<WeekData>("/api/schedule");
export const setDayMenu = (day: number, menu_id: number) =>
  req(`/api/schedule/${day}`, { method: "PUT", body: JSON.stringify({ menu_id }) });

// Shopping
export const getShoppingList = () => req<ShoppingList>("/api/shopping-list");
