import Link from "next/link";
import { articleUrl, formatDate, type ArticleCard as Card } from "@/lib/content";
import { Cover } from "./Cover";

function Meta({ a, light = false }: { a: Card; light?: boolean }) {
  return (
    <p className={`flex flex-wrap gap-x-3 gap-y-1 text-sm ${light ? "text-cream/70" : "text-roast"}`}>
      <span className="font-semibold">{a.category}</span>
      <span>{a.minutes} min read</span>
    </p>
  );
}

// Large lead story: image left, headline right on desktop.
export function LeadStory({ a }: { a: Card }) {
  return (
    <Link href={articleUrl(a)} className="group grid gap-6 md:grid-cols-12 md:gap-10">
      <Cover
        src={a.cover}
        alt={a.coverAlt || a.title}
        sizes="(min-width: 768px) 58vw, 100vw"
        priority
        className="aspect-[16/10] rounded-[3px] md:col-span-7"
        imgClassName="transition-transform duration-700 ease-[var(--ease-pour)] group-hover:scale-[1.03]"
      />
      <div className="flex flex-col justify-center md:col-span-5">
        <Meta a={a} />
        <h3 className="mt-3 text-3xl sm:text-4xl lg:text-[2.75rem]">
          <span className="link-underline">{a.title}</span>
        </h3>
        <p className="mt-4 max-w-prose text-charcoal/80">{a.excerpt}</p>
        <p className="mt-5 text-sm text-roast">{formatDate(a.publishedAt)}</p>
      </div>
    </Link>
  );
}

export function StoryCard({ a, sizes = "(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw" }: { a: Card; sizes?: string }) {
  return (
    <Link href={articleUrl(a)} className="group block">
      <Cover
        src={a.cover}
        alt={a.coverAlt || a.title}
        sizes={sizes}
        className="aspect-[3/2] rounded-[3px]"
        imgClassName="transition-transform duration-700 ease-[var(--ease-pour)] group-hover:scale-[1.04]"
      />
      <div className="mt-4">
        <Meta a={a} />
        <h3 className="mt-2 text-[1.5rem] leading-tight">
          <span className="link-underline">{a.title}</span>
        </h3>
        <p className="mt-2 line-clamp-2 text-[0.975rem] text-charcoal/75">{a.excerpt}</p>
      </div>
    </Link>
  );
}

// Text-first row used for trending lists and search results.
export function StoryRow({ a, index }: { a: Card; index?: number }) {
  return (
    <Link href={articleUrl(a)} className="group flex gap-4 border-t border-line py-5 first:border-t-0">
      {index !== undefined && (
        <span className="w-7 shrink-0 font-display text-2xl leading-none text-beige" aria-hidden="true">
          {index + 1}
        </span>
      )}
      <div className="min-w-0 flex-1">
        <Meta a={a} />
        <h3 className="mt-1.5 text-xl leading-snug">
          <span className="link-underline">{a.title}</span>
        </h3>
      </div>
      <Cover src={a.cover} alt="" sizes="112px" className="hidden h-20 w-28 shrink-0 rounded-[3px] sm:block" />
    </Link>
  );
}
