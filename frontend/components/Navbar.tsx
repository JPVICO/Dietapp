"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

const links = [
  { href: "/", label: "Inicio" },
  { href: "/menus", label: "Menús A / B" },
  { href: "/semana", label: "Semana" },
  { href: "/compras", label: "Lista de compras" },
  { href: "/alimentos", label: "Alimentos" },
  { href: "/perfil", label: "Perfil" },
];

export function Navbar() {
  const pathname = usePathname();
  return (
    <header className="border-b border-navy-100 bg-white sticky top-0 z-30">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center gap-6">
        <Link href="/" className="font-semibold text-navy-700 tracking-tight">
          Nutrición<span className="text-gold-600">.</span>
        </Link>
        <nav className="flex items-center gap-1 text-sm flex-wrap">
          {links.map((l) => {
            const active = pathname === l.href || (l.href !== "/" && pathname.startsWith(l.href));
            return (
              <Link
                key={l.href}
                href={l.href as any}
                className={cn(
                  "px-3 py-1.5 rounded-md transition",
                  active ? "bg-navy-700 text-white" : "text-navy-700 hover:bg-navy-100",
                )}
              >
                {l.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
