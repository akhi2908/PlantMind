"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ModeLink } from "@/lib/modes";

function onPath(path: string, href: string): boolean {
  return path === href || path.startsWith(`${href}/`);
}

export function ModeNav({ links, label }: { links: readonly ModeLink[]; label: string }) {
  const path = usePathname();
  return (
    <nav className="mode-nav" aria-label={label}>
      {links.map((item) => (
        <Link key={item.href} href={item.href} className={onPath(path, item.href) ? "on" : ""}>
          {item.label}
        </Link>
      ))}
    </nav>
  );
}
