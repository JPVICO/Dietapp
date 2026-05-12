"use client";
import useSWR from "swr";
import Link from "next/link";
import { fetcher } from "@/lib/api";
import type { Profile, WeekData } from "@/lib/types";
import { MacroSummary } from "@/components/MacroBar";
import { fmt } from "@/lib/utils";

export default function Dashboard() {
  const { data: profile } = useSWR<Profile>("/api/profile", fetcher);
  const { data: week } = useSWR<WeekData>("/api/schedule", fetcher);

  if (!profile || !week) return <div className="text-navy-600">Cargando…</div>;

  const today = new Date().getDay() || 7; // JS: Sun=0; ours: Mon=1..Sun=7
  const todayRow = week.days.find((d) => d.day_of_week === today) ?? week.days[0];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-navy-700">Hola, {profile.name}</h1>
        <p className="text-sm text-navy-600/80">
          Objetivo: {fmt(profile.calorie_target)} kcal · {profile.protein_target_g}P /
          {" "}{profile.carb_target_g}C / {profile.fat_target_g}F · meta {profile.goal}
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="card space-y-3">
          <div className="flex items-baseline justify-between">
            <h2 className="font-semibold">Hoy — {todayRow.label}</h2>
            <span className={todayRow.menu_code === "A" ? "pill-a" : "pill-b"}>
              Menú {todayRow.menu_code}
            </span>
          </div>
          <MacroSummary totals={todayRow.totals} target={week.target} />
          <Link href="/menus" className="btn-primary mt-2">Editar menú</Link>
        </div>

        <div className="card space-y-3">
          <h2 className="font-semibold">Promedio semanal</h2>
          <MacroSummary totals={week.weekly_average} target={week.target} />
          <div className="flex gap-2">
            <Link href="/semana" className="btn-ghost">Ver semana</Link>
            <Link href="/compras" className="btn-ghost">Lista de compras</Link>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="flex items-center justify-between mb-3">
          <h2 className="font-semibold">Plan de la semana</h2>
          <Link href="/semana" className="text-sm text-navy-600 hover:underline">Editar →</Link>
        </div>
        <div className="grid grid-cols-7 gap-2">
          {week.days.map((d) => (
            <div key={d.id} className="rounded-md border border-navy-100 p-2 text-center">
              <div className="text-xs text-navy-600">{d.label.slice(0, 3)}</div>
              <div className={d.menu_code === "A" ? "pill-a mt-1" : "pill-b mt-1"}>
                {d.menu_code}
              </div>
              <div className="text-xs mt-1 text-navy-700">{fmt(d.totals.kcal)} kcal</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
