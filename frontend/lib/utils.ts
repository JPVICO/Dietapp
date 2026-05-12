import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function fmt(n: number, decimals = 0) {
  return new Intl.NumberFormat("es-AR", {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(n);
}

/** Returns a CSS color hint for how close `value` is to `target`. */
export function macroStatus(value: number, target: number): "ok" | "warn" | "off" {
  if (!target) return "ok";
  const pct = value / target;
  if (pct >= 0.95 && pct <= 1.05) return "ok";
  if (pct >= 0.9 && pct <= 1.1) return "warn";
  return "off";
}
