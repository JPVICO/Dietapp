"use client";
import { useEffect, useState } from "react";
import useSWR, { mutate } from "swr";
import { fetcher, updateProfile, recalculateProfile } from "@/lib/api";
import type { Profile } from "@/lib/types";
import { fmt } from "@/lib/utils";

export default function PerfilPage() {
  const { data } = useSWR<Profile>("/api/profile", fetcher);
  const [p, setP] = useState<Profile | null>(null);

  useEffect(() => { if (data) setP(data); }, [data]);
  if (!p) return <div>Cargando…</div>;

  async function save() {
    await updateProfile(p!);
    await mutate("/api/profile");
  }
  async function recalc() {
    const np = await recalculateProfile();
    setP(np);
    await Promise.all([mutate("/api/profile"), mutate("/api/menus"), mutate("/api/schedule")]);
  }

  const bmi = p.weight_kg / Math.pow(p.height_cm / 100, 2);

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-semibold text-navy-700">Perfil</h1>
        <p className="text-sm text-navy-600/80">
          Datos biométricos y objetivos. Editá y guardá; usá <em>Recalcular</em> para obtener
          un nuevo plan macro a partir de BMR + TDEE − déficit.
        </p>
      </div>

      <div className="card grid md:grid-cols-2 gap-4">
        <Field label="Nombre" value={p.name}    onChange={(v) => setP({ ...p, name: v })} />
        <Field label="Edad"   value={p.age}     onChange={(v) => setP({ ...p, age: Number(v) || 0 })} numeric />
        <Field label="Sexo (M/F)" value={p.sex} onChange={(v) => setP({ ...p, sex: v })} />
        <Field label="Altura (cm)" value={p.height_cm} onChange={(v) => setP({ ...p, height_cm: Number(v) || 0 })} numeric />
        <Field label="Peso (kg)"  value={p.weight_kg}  onChange={(v) => setP({ ...p, weight_kg: Number(v) || 0 })} numeric />
        <Field label="Factor de actividad" value={p.activity_factor}
               onChange={(v) => setP({ ...p, activity_factor: Number(v) || 0 })} numeric
               hint="1.2 sedentario · 1.55 5d/sem · 1.725 atleta" />
        <Field label="Objetivo (fat_loss / maintain / muscle)" value={p.goal}
               onChange={(v) => setP({ ...p, goal: v })} />
        <Field label="Déficit (kcal/día)" value={p.deficit_kcal} numeric
               onChange={(v) => setP({ ...p, deficit_kcal: Number(v) || 0 })} />
      </div>

      <div className="card grid md:grid-cols-5 gap-4">
        <Field label="Calorías" value={p.calorie_target} numeric
               onChange={(v) => setP({ ...p, calorie_target: Number(v) || 0 })} />
        <Field label="Proteína g" value={p.protein_target_g} numeric
               onChange={(v) => setP({ ...p, protein_target_g: Number(v) || 0 })} />
        <Field label="Carbs g" value={p.carb_target_g} numeric
               onChange={(v) => setP({ ...p, carb_target_g: Number(v) || 0 })} />
        <Field label="Grasa g" value={p.fat_target_g} numeric
               onChange={(v) => setP({ ...p, fat_target_g: Number(v) || 0 })} />
        <Field label="Fibra g" value={p.fiber_target_g} numeric
               onChange={(v) => setP({ ...p, fiber_target_g: Number(v) || 0 })} />
      </div>

      <div className="flex items-center gap-3">
        <button onClick={save} className="btn-primary">Guardar</button>
        <button onClick={recalc} className="btn-ghost">Recalcular desde BMR/TDEE</button>
        <span className="text-sm text-navy-600/70">
          BMI actual: <strong>{fmt(bmi, 1)}</strong> · Agua: {fmt(p.water_target_ml)} ml
        </span>
      </div>
    </div>
  );
}

function Field({
  label, value, onChange, numeric, hint,
}: {
  label: string;
  value: string | number;
  onChange: (v: string) => void;
  numeric?: boolean;
  hint?: string;
}) {
  return (
    <label className="text-xs text-navy-600 block">
      {label}
      <input
        type={numeric ? "number" : "text"}
        className="input w-full mt-0.5"
        value={String(value ?? "")}
        onChange={(e) => onChange(e.target.value)}
      />
      {hint && <span className="text-[10px] text-navy-600/60">{hint}</span>}
    </label>
  );
}
