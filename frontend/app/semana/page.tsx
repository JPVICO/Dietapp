"use client";
import useSWR, { mutate } from "swr";
import { fetcher, setDayMenu } from "@/lib/api";
import type { WeekData, Menu } from "@/lib/types";
import { MacroSummary } from "@/components/MacroBar";
import { fmt, macroStatus, cn } from "@/lib/utils";

export default function SemanaPage() {
  const { data: week } = useSWR<WeekData>("/api/schedule", fetcher);
  const { data: menus } = useSWR<Menu[]>("/api/menus", fetcher);
  if (!week || !menus) return <div>Cargando…</div>;

  async function change(day_of_week: number, menu_id: number) {
    await setDayMenu(day_of_week, menu_id);
    await Promise.all([mutate("/api/schedule"), mutate("/api/shopping-list")]);
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-navy-700">Semana</h1>
      <p className="text-sm text-navy-600/80">
        Asigná Menú A o B a cada día. La lista de compras se recalcula automáticamente.
      </p>

      <div className="card overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left text-navy-600 border-b border-navy-100">
              <th className="py-2 pr-4">Día</th>
              <th className="pr-4">Menú</th>
              <th className="text-right pr-4">Calorías</th>
              <th className="text-right pr-4">Proteína</th>
              <th className="text-right pr-4">Carbs</th>
              <th className="text-right pr-4">Grasas</th>
              <th className="text-right">Fibra</th>
            </tr>
          </thead>
          <tbody>
            {week.days.map((d) => {
              const s = macroStatus(d.totals.kcal, week.target.kcal);
              return (
                <tr key={d.id} className="border-b border-navy-50">
                  <td className="py-2 pr-4 font-medium">{d.label}</td>
                  <td className="pr-4">
                    <select
                      className="input"
                      value={d.menu_id}
                      onChange={(e) => change(d.day_of_week, Number(e.target.value))}
                    >
                      {menus.map((m) => (
                        <option key={m.id} value={m.id}>Menú {m.code} — {m.name.slice(0, 40)}</option>
                      ))}
                    </select>
                  </td>
                  <td className={cn("pr-4 text-right tabular-nums",
                    s === "ok" ? "text-success" : s === "warn" ? "text-warning" : "text-danger")}>
                    {fmt(d.totals.kcal)}
                  </td>
                  <td className="pr-4 text-right tabular-nums">{fmt(d.totals.protein_g, 1)}</td>
                  <td className="pr-4 text-right tabular-nums">{fmt(d.totals.carb_g, 1)}</td>
                  <td className="pr-4 text-right tabular-nums">{fmt(d.totals.fat_g, 1)}</td>
                  <td className="text-right tabular-nums">{fmt(d.totals.fiber_g, 1)}</td>
                </tr>
              );
            })}
          </tbody>
          <tfoot>
            <tr className="border-t border-navy-100">
              <td className="py-2 pr-4 font-semibold">Promedio</td>
              <td className="pr-4"></td>
              <td className="pr-4 text-right font-semibold tabular-nums">
                {fmt(week.weekly_average.kcal)}
              </td>
              <td className="pr-4 text-right font-semibold tabular-nums">
                {fmt(week.weekly_average.protein_g, 1)}
              </td>
              <td className="pr-4 text-right font-semibold tabular-nums">
                {fmt(week.weekly_average.carb_g, 1)}
              </td>
              <td className="pr-4 text-right font-semibold tabular-nums">
                {fmt(week.weekly_average.fat_g, 1)}
              </td>
              <td className="text-right font-semibold tabular-nums">
                {fmt(week.weekly_average.fiber_g, 1)}
              </td>
            </tr>
            <tr className="text-navy-600/70">
              <td className="py-1 pr-4">Objetivo</td>
              <td className="pr-4"></td>
              <td className="pr-4 text-right tabular-nums">{fmt(week.target.kcal)}</td>
              <td className="pr-4 text-right tabular-nums">{week.target.protein_g}</td>
              <td className="pr-4 text-right tabular-nums">{week.target.carb_g}</td>
              <td className="pr-4 text-right tabular-nums">{week.target.fat_g}</td>
              <td className="text-right tabular-nums">{week.target.fiber_g}</td>
            </tr>
          </tfoot>
        </table>
      </div>

      <div className="card">
        <h2 className="font-semibold mb-3">Promedio semanal vs objetivo</h2>
        <MacroSummary totals={week.weekly_average} target={week.target} />
      </div>
    </div>
  );
}
