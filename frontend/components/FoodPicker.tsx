"use client";
import { useEffect, useRef, useState } from "react";
import useSWR from "swr";
import { fetcher } from "@/lib/api";
import type { Food } from "@/lib/types";
import { cn } from "@/lib/utils";

export function FoodPicker({
  value, onChange, placeholder = "Buscar alimento…",
}: {
  value?: Food | null;
  onChange: (f: Food) => void;
  placeholder?: string;
}) {
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const { data } = useSWR<Food[]>(
    open ? `/api/foods${q ? `?q=${encodeURIComponent(q)}` : ""}` : null,
    fetcher,
  );

  useEffect(() => {
    function onDoc(e: MouseEvent) {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    }
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);

  return (
    <div ref={ref} className="relative">
      <input
        className="input w-full"
        placeholder={value?.name || placeholder}
        value={q}
        onFocus={() => setOpen(true)}
        onChange={(e) => { setQ(e.target.value); setOpen(true); }}
      />
      {open && (
        <div className="absolute z-20 mt-1 w-full max-h-64 overflow-auto rounded-md border border-navy-100 bg-white shadow-lg">
          {(data || []).slice(0, 40).map((f) => (
            <button
              key={f.id}
              type="button"
              className={cn(
                "block w-full text-left px-3 py-1.5 text-sm hover:bg-navy-50",
                value?.id === f.id && "bg-navy-50",
              )}
              onClick={() => { onChange(f); setOpen(false); setQ(""); }}
            >
              <span className="font-medium">{f.name}</span>
              <span className="ml-2 text-xs text-navy-600/70">
                {f.category} · {f.kcal.toFixed(0)} kcal · {f.protein_g}P
              </span>
            </button>
          ))}
          {data && data.length === 0 && (
            <div className="px-3 py-2 text-sm text-navy-600/70">Sin resultados</div>
          )}
        </div>
      )}
    </div>
  );
}
