"use client";
import useSWR from "swr";
import { fetcher } from "@/lib/api";
import type { ShoppingList } from "@/lib/types";
import { fmt } from "@/lib/utils";
import { Download } from "lucide-react";

export default function ComprasPage() {
  const { data } = useSWR<ShoppingList>("/api/shopping-list", fetcher);
  if (!data) return <div>Cargando…</div>;

  function exportTxt() {
    let txt = `LISTA DE COMPRAS — semana ${new Date().toLocaleDateString("es-AR")}\n\n`;
    for (const [cat, items] of Object.entries(data.categories)) {
      txt += `═ ${cat} ═\n`;
      for (const it of items) {
        txt += `  ${it.name.padEnd(34)} ${fmt(it.rounded_amount, it.unit === "kg" ? 1 : 0)} ${it.unit}\n`;
      }
      txt += "\n";
    }
    const blob = new Blob([txt], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "lista_compras.txt"; a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div className="space-y-6">
      <div className="flex items-baseline justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-navy-700">Lista de compras</h1>
          <p className="text-sm text-navy-600/80">
            Agregada automáticamente desde tu semana. Cantidades con buffer de 10% para mermas.
          </p>
        </div>
        <button onClick={exportTxt} className="btn-primary">
          <Download className="w-4 h-4" /> Exportar
        </button>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {Object.entries(data.categories).map(([cat, items]) => (
          <div key={cat} className="card">
            <h2 className="font-semibold text-navy-700 mb-3 border-b border-navy-100 pb-2">
              {cat} <span className="text-xs font-normal text-navy-600/60 ml-2">{items.length} ítems</span>
            </h2>
            <div className="space-y-1.5">
              {items.map((it) => (
                <div key={it.food_id} className="flex items-baseline justify-between text-sm">
                  <span className="text-navy-700">{it.name}</span>
                  <span className="tabular-nums font-medium">
                    {fmt(it.rounded_amount, it.unit === "kg" ? 1 : 0)} {it.unit}
                    <span className="ml-2 text-xs text-navy-600/60">
                      ({fmt(it.total_grams)} g exactos)
                    </span>
                  </span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
