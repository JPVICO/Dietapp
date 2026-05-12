"use client";
import { useState } from "react";
import useSWR, { mutate } from "swr";
import { fetcher, addItem, updateItem, deleteItem } from "@/lib/api";
import type { Food, Menu, MealItem, MealType } from "@/lib/types";
import { MEAL_LABELS, MEAL_ORDER } from "@/lib/types";
import { MacroSummary } from "@/components/MacroBar";
import { FoodPicker } from "@/components/FoodPicker";
import { fmt } from "@/lib/utils";
import { Trash2, Plus } from "lucide-react";

function useTarget() {
  const { data } = useSWR<{ calorie_target: number; protein_target_g: number;
    carb_target_g: number; fat_target_g: number; fiber_target_g: number; }>(
    "/api/profile", fetcher,
  );
  return data
    ? { kcal: data.calorie_target, protein_g: data.protein_target_g,
        carb_g: data.carb_target_g, fat_g: data.fat_target_g, fiber_g: data.fiber_target_g }
    : { kcal: 0, protein_g: 0, carb_g: 0, fat_g: 0, fiber_g: 0 };
}

function MenuCard({ menu }: { menu: Menu }) {
  const target = useTarget();
  const [adding, setAdding] = useState<MealType | null>(null);
  const [newFood, setNewFood] = useState<Food | null>(null);
  const [newGrams, setNewGrams] = useState("");

  async function add(meal_type: MealType) {
    if (!newFood || !Number(newGrams)) return;
    await addItem(menu.id, { meal_type, food_id: newFood.id, grams: Number(newGrams) });
    setNewFood(null); setNewGrams(""); setAdding(null);
    await Promise.all([mutate("/api/menus"), mutate("/api/schedule")]);
  }
  async function changeGrams(it: MealItem, grams: number) {
    await updateItem(it.menu_id, it.id, {
      meal_type: it.meal_type, food_id: it.food_id, grams, position: it.position, note: it.note,
    });
    await Promise.all([mutate("/api/menus"), mutate("/api/schedule")]);
  }
  async function remove(it: MealItem) {
    await deleteItem(it.menu_id, it.id);
    await Promise.all([mutate("/api/menus"), mutate("/api/schedule")]);
  }

  return (
    <div className="card space-y-4">
      <div className="flex items-baseline justify-between">
        <div>
          <div className="flex items-center gap-2">
            <span className={menu.code === "A" ? "pill-a" : "pill-b"}>Menú {menu.code}</span>
            <h2 className="font-semibold text-navy-700">{menu.name}</h2>
          </div>
          <p className="text-xs text-navy-600/70 mt-0.5">
            {fmt(menu.totals.kcal)} kcal · {fmt(menu.totals.protein_g)}P /
            {" "}{fmt(menu.totals.carb_g)}C / {fmt(menu.totals.fat_g)}F
          </p>
        </div>
      </div>

      <MacroSummary totals={menu.totals} target={target} />

      <div className="space-y-4">
        {MEAL_ORDER.map((mt) => {
          const group = menu.meals.find((m) => m.meal_type === mt);
          const items = group?.items || [];
          return (
            <div key={mt}>
              <div className="flex items-center justify-between mb-1.5">
                <h3 className="text-sm font-semibold text-navy-700">{MEAL_LABELS[mt]}</h3>
                <div className="text-xs text-navy-600/70">
                  {fmt(group?.totals.kcal || 0)} kcal · {fmt(group?.totals.protein_g || 0)}P
                </div>
              </div>
              <div className="space-y-1">
                {items.map((it) => (
                  <div key={it.id} className="flex items-center gap-2 text-sm">
                    <span className="flex-1 truncate">{it.food_name}</span>
                    <input
                      type="number"
                      className="input w-20 text-right"
                      defaultValue={it.grams}
                      onBlur={(e) => {
                        const g = Number(e.target.value);
                        if (g > 0 && g !== it.grams) changeGrams(it, g);
                      }}
                    />
                    <span className="text-xs text-navy-600/70 w-8">g</span>
                    <span className="text-xs text-navy-600 w-20 text-right">
                      {fmt(it.kcal)} kcal
                    </span>
                    <button onClick={() => remove(it)} className="btn-danger p-1">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
                {adding === mt ? (
                  <div className="flex items-center gap-2 mt-2">
                    <div className="flex-1"><FoodPicker value={newFood} onChange={setNewFood} /></div>
                    <input
                      type="number"
                      className="input w-20 text-right"
                      placeholder="g"
                      value={newGrams}
                      onChange={(e) => setNewGrams(e.target.value)}
                    />
                    <button onClick={() => add(mt)} className="btn-primary">Agregar</button>
                    <button onClick={() => { setAdding(null); setNewFood(null); setNewGrams(""); }}
                            className="btn-ghost">Cancelar</button>
                  </div>
                ) : (
                  <button onClick={() => setAdding(mt)}
                          className="text-xs text-navy-600 hover:text-navy-800 flex items-center gap-1 mt-1">
                    <Plus className="w-3.5 h-3.5" /> agregar alimento
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function MenusPage() {
  const { data: menus } = useSWR<Menu[]>("/api/menus", fetcher);
  if (!menus) return <div>Cargando…</div>;
  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold text-navy-700">Menús A / B</h1>
      <p className="text-sm text-navy-600/80">
        Editá ambos menús lado a lado. Los gramos se autocalculan contra tu base de alimentos.
      </p>
      <div className="grid md:grid-cols-2 gap-6">
        {menus.map((m) => <MenuCard key={m.id} menu={m} />)}
      </div>
    </div>
  );
}
