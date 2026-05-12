"use client";
import { useMemo, useState } from "react";
import useSWR, { mutate } from "swr";
import { fetcher, createFood, deleteFood } from "@/lib/api";
import type { Food } from "@/lib/types";
import { fmt } from "@/lib/utils";
import { Trash2, Plus } from "lucide-react";

const EMPTY: Omit<Food, "id"> = {
  name: "", category: "", kcal: 0, protein_g: 0, carb_g: 0, fat_g: 0, fiber_g: 0,
  purchase_unit: "g", notes: "",
};

export default function AlimentosPage() {
  const [q, setQ] = useState("");
  const { data } = useSWR<Food[]>(`/api/foods${q ? `?q=${encodeURIComponent(q)}` : ""}`, fetcher);
  const [form, setForm] = useState<Omit<Food, "id">>(EMPTY);
  const [open, setOpen] = useState(false);

  const byCat = useMemo(() => {
    const out: Record<string, Food[]> = {};
    for (const f of data || []) (out[f.category] ||= []).push(f);
    return out;
  }, [data]);

  async function add() {
    if (!form.name || !form.category) return;
    await createFood({ ...form, name: form.name.toUpperCase(), category: form.category.toUpperCase() });
    setForm(EMPTY); setOpen(false);
    await mutate((key) => typeof key === "string" && key.startsWith("/api/foods"), undefined, { revalidate: true });
  }
  async function remove(id: number) {
    if (!confirm("¿Eliminar?")) return;
    await deleteFood(id);
    await mutate((key) => typeof key === "string" && key.startsWith("/api/foods"), undefined, { revalidate: true });
  }

  return (
    <div className="space-y-6">
      <div className="flex items-baseline justify-between">
        <h1 className="text-2xl font-semibold text-navy-700">Base de alimentos</h1>
        <button onClick={() => setOpen(!open)} className="btn-primary">
          <Plus className="w-4 h-4" /> Agregar alimento
        </button>
      </div>

      {open && (
        <div className="card space-y-3">
          <div className="grid md:grid-cols-3 gap-2">
            <input className="input" placeholder="Nombre" value={form.name}
              onChange={(e) => setForm({ ...form, name: e.target.value })} />
            <input className="input" placeholder="Categoría (CARNES, FRUTAS…)" value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })} />
            <input className="input" placeholder="Notas (opcional)" value={form.notes || ""}
              onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          </div>
          <div className="grid md:grid-cols-5 gap-2">
            {(["kcal", "protein_g", "carb_g", "fat_g", "fiber_g"] as const).map((k) => (
              <label key={k} className="text-xs text-navy-600">
                {k.replace("_g", " g")}
                <input type="number" step="0.1" className="input w-full mt-0.5"
                  value={form[k] as number}
                  onChange={(e) => setForm({ ...form, [k]: Number(e.target.value) })} />
              </label>
            ))}
          </div>
          <p className="text-xs text-navy-600/70">Todos los valores son por 100 g.</p>
          <div className="flex gap-2">
            <button onClick={add} className="btn-primary">Guardar</button>
            <button onClick={() => { setOpen(false); setForm(EMPTY); }} className="btn-ghost">Cancelar</button>
          </div>
        </div>
      )}

      <input className="input w-full" placeholder="Buscar por nombre o categoría…"
        value={q} onChange={(e) => setQ(e.target.value)} />

      {Object.entries(byCat).sort().map(([cat, foods]) => (
        <div key={cat} className="card">
          <h2 className="font-semibold text-navy-700 mb-2">{cat}</h2>
          <table className="w-full text-sm">
            <thead className="text-xs text-navy-600">
              <tr><th className="text-left pb-1">Alimento</th><th className="text-right">kcal</th>
                <th className="text-right">P</th><th className="text-right">C</th>
                <th className="text-right">F</th><th className="text-right">Fibra</th><th></th></tr>
            </thead>
            <tbody>
              {foods.map((f) => (
                <tr key={f.id} className="border-t border-navy-50">
                  <td className="py-1">{f.name}</td>
                  <td className="text-right tabular-nums">{fmt(f.kcal)}</td>
                  <td className="text-right tabular-nums">{fmt(f.protein_g, 1)}</td>
                  <td className="text-right tabular-nums">{fmt(f.carb_g, 1)}</td>
                  <td className="text-right tabular-nums">{fmt(f.fat_g, 1)}</td>
                  <td className="text-right tabular-nums">{fmt(f.fiber_g, 1)}</td>
                  <td className="text-right">
                    <button onClick={() => remove(f.id)} className="btn-danger p-1">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </div>
  );
}
