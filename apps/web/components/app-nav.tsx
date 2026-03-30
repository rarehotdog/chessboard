"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { navigation } from "../lib/dashboard-data";

export function AppNav() {
  const pathname = usePathname();

  return (
    <nav className="app-nav" aria-label="Primary">
      {navigation.map((item) => {
        const isActive = pathname === item.href;
        return (
          <Link
            key={item.href}
            href={item.href}
            className={isActive ? "app-nav__link app-nav__link--active" : "app-nav__link"}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
