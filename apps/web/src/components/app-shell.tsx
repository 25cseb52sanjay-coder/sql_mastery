"use client";

import { LogIn, LogOut, Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ThemeToggle } from "@/components/theme-toggle";
import { apiFetch } from "@/lib/api";
import { NAV_ITEMS } from "@/lib/navigation";

interface CurrentUser {
  id: string;
  email: string;
  role: string;
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [user, setUser] = useState<CurrentUser | null>(null);
  const [authChecked, setAuthChecked] = useState(false);

  useEffect(() => {
    let active = true;
    apiFetch<CurrentUser>("/auth/me")
      .then((data) => {
        if (active) setUser(data);
      })
      .catch(() => {
        if (active) setUser(null);
      })
      .finally(() => {
        if (active) setAuthChecked(true);
      });
    return () => {
      active = false;
    };
  }, [pathname]);

  async function handleLogout() {
    try {
      await apiFetch("/auth/logout", { method: "POST" });
    } finally {
      setUser(null);
      setMobileOpen(false);
      router.push("/login");
      router.refresh();
    }
  }

  const navLinks = (
    <nav className="space-y-1" aria-label="Primary navigation">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const active =
          item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        return (
          <Link
            key={item.href}
            href={item.href}
            onClick={() => setMobileOpen(false)}
            className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition ${
              active
                ? "bg-primary/15 text-primary"
                : "text-muted hover:bg-background hover:text-foreground"
            }`}
          >
            <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{item.label}</span>
          </Link>
        );
      })}
    </nav>
  );

  const authFooter = (
    <div className="mt-4 border-t border-border pt-4">
      {!authChecked ? (
        <p className="px-3 text-xs text-muted">Checking session…</p>
      ) : user ? (
        <div className="space-y-2 px-2">
          <p className="truncate text-xs text-muted" title={user.email}>
            {user.email}
          </p>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2 rounded-md border border-border px-3 py-2 text-sm font-medium text-foreground transition hover:border-primary"
          >
            <LogOut className="h-4 w-4" aria-hidden="true" />
            <span>Sign Out</span>
          </button>
        </div>
      ) : (
        <Link
          href="/login"
          onClick={() => setMobileOpen(false)}
          className="flex items-center gap-2 rounded-md border border-border px-3 py-2 text-sm font-medium text-foreground transition hover:border-primary"
        >
          <LogIn className="h-4 w-4" aria-hidden="true" />
          <span>Sign In</span>
        </Link>
      )}
    </div>
  );

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      {/* Desktop sidebar */}
      <aside className="hidden w-64 shrink-0 border-r border-border bg-surface p-4 lg:flex lg:flex-col">
        <div className="mb-6 flex items-center justify-between px-2">
          <Link href="/" className="text-lg font-bold tracking-tight">
            SQL <span className="text-primary">MASTERY</span>
          </Link>
          <ThemeToggle />
        </div>
        <div className="flex-1 overflow-y-auto">{navLinks}</div>
        {authFooter}
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <button
            type="button"
            aria-label="Close navigation menu"
            className="fixed inset-0 bg-black/40"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 flex w-72 max-w-[80vw] flex-col border-r border-border bg-surface p-4">
            <div className="mb-6 flex items-center justify-between px-2">
              <Link
                href="/"
                onClick={() => setMobileOpen(false)}
                className="text-lg font-bold tracking-tight"
              >
                SQL <span className="text-primary">MASTERY</span>
              </Link>
              <button
                type="button"
                aria-label="Close menu"
                onClick={() => setMobileOpen(false)}
                className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-border"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">{navLinks}</div>
            {authFooter}
          </aside>
        </div>
      )}

      {/* Main area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-border bg-surface px-4 py-3 lg:hidden">
          <button
            type="button"
            aria-label="Open navigation menu"
            onClick={() => setMobileOpen(true)}
            className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-border"
          >
            <Menu className="h-4 w-4" />
          </button>
          <Link href="/" className="text-base font-bold tracking-tight">
            SQL <span className="text-primary">MASTERY</span>
          </Link>
          <ThemeToggle />
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-8">{children}</main>
      </div>
    </div>
  );
}
