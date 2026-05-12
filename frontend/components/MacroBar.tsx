"use client";
import { cn, fmt, macroStatus } from "@/lib/utils";

export function MacroBar({
  label, value, target, unit = "g",
}: { label: string; value: number; target: number; unit?: string }) {
  const pct = target ? Math.min(150, Math.round((value / target) * 100)) : 0;
  const status = macroStatus(value, target);
  const color =
    status === "ok" ? "bg-success" : status === "warn" ? "bg-warning" : "bg-danger";

  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs">
        <span className="font-medium text-navy-700">{label}</span>
        <span className="text-navy-600">
          {fmt(value, unit === "kcal" ? 0 : 1)} / {fmt(target)} {unit}
          <span className="ml-2 text-navy-600/70">({pct}%)</span>
        </span>
      </div>
      <div className="h-2 rounded-full bg-navy-100 overflow-hidden">
        <div className={cn("h-full transition-all", color)} style={{ width: `${Math.min(100, pct)}%` }} />
      </div>
    </div>
  );
}

export function MacroSummary({ totals, target }: {
  totals: { kcal: number; protein_g: number; carb_g: number; fat_g: number; fiber_g: number };
  target: { kcal: number; protein_g: number; carb_g: number; fat_g: number; fiber_g: number };
}) {
  return (
    <div className="space-y-2.5">
      <MacroBar label="Calorías" value={totals.kcal} target={target.kcal} unit="kcal" />
      <MacroBar label="Proteínas" value={totals.protein_g} target={target.protein_g} />
      <MacroBar label="Carbohidratos" value={totals.carb_g} target={target.carb_g} />
      <MacroBar label="Grasas" value={totals.fat_g} target={target.fat_g} />
      <MacroBar label="Fibra" value={totals.fiber_g} target={target.fiber_g} />
    </div>
  );
}
