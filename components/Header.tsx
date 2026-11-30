"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { nav } from "@/lib/site";
import { Logo } from "./Logo";

export function Header() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => setOpen(false), [pathname]);
  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
  }, [open]);

  const isActive = (href: string) => pathname === href || pathname.startsWith(href + "/");

  return (
    <header
      className={`sticky top-0 z-40 transition-[background-color,box-shadow] duration-300 ${
        scrolled ? "bg-cream/90 shadow-[0_1px_0_var(--color-line)] backdrop-blur-md" : "bg-cream"
      }`}
    >
      <div className="wrap flex h-[4.25rem] items-center justify-between gap-6 lg:h-20">
        <Link href="/" aria-label="Coffeezone71 home" className="shrink-0">
          <Logo />
        </Link>

        <nav aria-label="Main" className="hidden items-center gap-7 lg:flex">
          {nav.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive(item.href) ? "page" : undefined}
              className={`relative py-2 text-[0.9375rem] font-medium transition-colors ${
                isActive(item.href) ? "text-espresso" : "text-charcoal/75 hover:text-espresso"
              }`}
            >
              {item.label}
              {isActive(item.href) && <span className="absolute inset-x-0 -bottom-0.5 h-px bg-espresso" />}
            </Link>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            href="/blog#search"
            aria-label="Search articles"
            className="grid h-11 w-11 place-items-center rounded-full text-espresso transition-colors hover:bg-espresso/5"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
              <circle cx="11" cy="11" r="7" />
              <path d="m20 20-3.5-3.5" strokeLinecap="round" />
            </svg>
          </Link>
          <Link href="/contact" className="btn btn-primary hidden !min-h-10 !px-5 sm:inline-flex">
            Contact
          </Link>
          <button
            type="button"
            className="grid h-11 w-11 place-items-center rounded-full text-espresso lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((o) => !o)}
          >
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
              {open ? <path d="M6 6l12 12M18 6 6 18" strokeLinecap="round" /> : <path d="M4 8h16M4 16h16" strokeLinecap="round" />}
            </svg>
          </button>
        </div>
      </div>

      <div
        id="mobile-menu"
        className={`on-dark fixed inset-x-0 bottom-0 top-[4.25rem] z-30 bg-espresso text-cream transition-[opacity,visibility] duration-300 lg:hidden ${
          open ? "visible opacity-100" : "invisible opacity-0"
        }`}
      >
        <nav aria-label="Mobile" className="wrap flex h-full flex-col overflow-y-auto pb-10 pt-6">
          <Link href="/" className="border-b border-cream/10 py-4 font-display text-3xl text-cream">
            Home
          </Link>
          {nav.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              aria-current={isActive(item.href) ? "page" : undefined}
              className="border-b border-cream/10 py-4 font-display text-3xl text-cream"
            >
              {item.label}
            </Link>
          ))}
          <Link href="/contact" className="btn btn-light mt-8 w-full">
            Contact Sunil
          </Link>
        </nav>
      </div>
    </header>
  );
}
