import type { Metadata } from "next";
import Link from "next/link";
import { Cover } from "@/components/Cover";
import { PageIntro } from "@/components/PageIntro";
import { readingTime } from "@/lib/content";
import { getArticles } from "@/lib/store";

export const metadata: Metadata = {
  title: "Coffee Knowledge",
  description: "Ten foundations of coffee: history, origins, Arabica vs Robusta, processing, roasting, brewing, espresso, tasting, myths and world coffee culture.",
  alternates: { canonical: "/knowledge" },
};

export default async function KnowledgePage() {
  const list = await getArticles("knowledge");
  const [first, ...rest] = list;

  return (
    <>
      <PageIntro
        title="Coffee Knowledge"
        lede="Everything that happens between a coffee cherry and your cup, in ten clear chapters. Read them in order or start with what interests you most."
      />

      {first && (
        <section className="wrap">
          <Link href={`/knowledge/${first.slug}`} className="group grid gap-8 border-t border-espresso/20 pt-10 md:grid-cols-12">
            <span className="font-display text-6xl text-beige md:col-span-1">01</span>
            <div className="md:col-span-5">
              <p className="kicker">{first.category}</p>
              <h2 className="mt-2 text-4xl sm:text-5xl"><span className="link-underline">{first.title}</span></h2>
              <p className="mt-4 text-charcoal/80">{first.excerpt}</p>
              <p className="mt-4 text-sm text-roast">{readingTime(first.body)} min read</p>
            </div>
            <Cover src={first.cover} alt={first.coverAlt || first.title} sizes="(min-width: 768px) 50vw, 100vw" className="aspect-[16/10] rounded-[3px] md:col-span-6" />
          </Link>
        </section>
      )}

      <section className="wrap pb-24 pt-12">
        <ol className="grid gap-x-12 md:grid-cols-2">
          {rest.map((k, i) => (
            <li key={k.id} className="border-t border-espresso/20">
              <Link href={`/knowledge/${k.slug}`} className="group grid grid-cols-[3rem_1fr] gap-4 py-8 sm:grid-cols-[3.5rem_1fr_7rem]">
                <span className="font-display text-4xl leading-none text-beige">{String(i + 2).padStart(2, "0")}</span>
                <span>
                  <span className="kicker block">{k.category}</span>
                  <span className="mt-1.5 block font-display text-[1.65rem] leading-tight text-espresso"><span className="link-underline">{k.title}</span></span>
                  <span className="mt-2 block text-[0.95rem] text-charcoal/75">{k.excerpt}</span>
                </span>
                <Cover src={k.cover} alt="" sizes="112px" className="hidden aspect-square rounded-full sm:block" />
              </Link>
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}
