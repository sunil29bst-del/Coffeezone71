import type { Metadata } from "next";
import Link from "next/link";
import { Logo } from "@/components/Logo";
import { logout } from "../actions";

export const metadata: Metadata = { title: "Admin", robots: { index: false, follow: false } };

const links = [
  { href: "/admin", label: "Articles" },
  { href: "/admin/articles/new", label: "New article" },
  { href: "/admin/videos", label: "Videos" },
  { href: "/admin/inbox", label: "Inbox & subscribers" },
];

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-dvh bg-[#faf7f2]">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6">
          <Link href="/admin" className="flex items-center gap-3">
            <Logo />
            <span className="rounded-full bg-espresso px-2.5 py-0.5 text-xs font-semibold text-cream">Admin</span>
          </Link>
          <div className="flex items-center gap-2">
            <Link href="/" target="_blank" className="btn btn-ghost !min-h-10 !px-4 text-sm">View site</Link>
            <form action={logout}><button className="btn !min-h-10 !px-4 text-sm text-roast hover:text-espresso">Sign out</button></form>
          </div>
        </div>
        <nav aria-label="Admin" className="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-2 sm:px-4">
          {links.map((l) => (
            <Link key={l.href} href={l.href} className="shrink-0 rounded-t-md px-4 py-3 text-sm font-medium text-charcoal/75 hover:bg-cream hover:text-espresso">
              {l.label}
            </Link>
          ))}
        </nav>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6 sm:py-10">{children}</main>
    </div>
  );
}
