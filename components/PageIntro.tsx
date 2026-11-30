import Link from "next/link";

export function PageIntro({
  title,
  lede,
  crumbs,
  children,
}: {
  title: string;
  lede?: string;
  crumbs?: { href: string; label: string }[];
  children?: React.ReactNode;
}) {
  return (
    <section className="wrap pb-12 pt-10 sm:pt-14 lg:pb-16 lg:pt-20">
      {crumbs && (
        <nav aria-label="Breadcrumb" className="mb-6 text-sm text-roast">
          <ol className="flex flex-wrap gap-2">
            {crumbs.map((c, i) => (
              <li key={c.href} className="flex gap-2">
                {i > 0 && <span aria-hidden="true">/</span>}
                <Link href={c.href} className="hover:text-espresso">{c.label}</Link>
              </li>
            ))}
          </ol>
        </nav>
      )}
      <h1 className="max-w-4xl text-[2.75rem] sm:text-6xl lg:text-7xl">{title}</h1>
      {lede && <p className="mt-6 max-w-2xl text-lg text-charcoal/80 sm:text-xl">{lede}</p>}
      {children}
    </section>
  );
}

export function SectionHead({ title, lede, href, linkLabel }: { title: string; lede?: string; href?: string; linkLabel?: string }) {
  return (
    <div className="mb-10 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div className="max-w-2xl">
        <h2 className="text-4xl sm:text-5xl">{title}</h2>
        {lede && <p className="mt-3 text-charcoal/75">{lede}</p>}
      </div>
      {href && (
        <Link href={href} className="shrink-0 font-semibold text-espresso">
          <span className="link-underline">{linkLabel}</span>
        </Link>
      )}
    </div>
  );
}
