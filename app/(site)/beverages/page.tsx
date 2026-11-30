import type { Metadata } from "next";
import Link from "next/link";
import { Cover } from "@/components/Cover";
import { PageIntro } from "@/components/PageIntro";
import { getArticles } from "@/lib/store";

export const metadata: Metadata = {
  title: "Coffee Beverages",
  description: "Recipes for espresso, Americano, cappuccino, latte, flat white, cortado, macchiato, mocha, affogato and cold brew, with ratios, methods and facts.",
  alternates: { canonical: "/beverages" },
};

export default async function BeveragesPage() {
  const drinks = await getArticles("beverage");

  return (
    <>
      <PageIntro
        title="Coffee Beverages"
        lede="The classic coffee menu, one drink at a time. Every recipe has ingredients, ratios, a step-by-step method and a few stories worth telling at the bar."
      />
      <section className="wrap pb-24">
        <ul className="grid gap-x-8 gap-y-14 sm:grid-cols-2 lg:grid-cols-3">
          {drinks.map((d, i) => (
            <li key={d.id} className={i === 0 ? "sm:col-span-2 lg:col-span-2 lg:row-span-2" : ""}>
              <Link href={`/beverages/${d.slug}`} className="group block">
                <Cover
                  src={d.cover}
                  alt={d.coverAlt || d.title}
                  sizes={i === 0 ? "(min-width: 1024px) 66vw, 100vw" : "(min-width: 1024px) 33vw, 50vw"}
                  className={`rounded-[3px] ${i === 0 ? "aspect-[4/3]" : "aspect-[4/3]"}`}
                  imgClassName="transition-transform duration-700 ease-[var(--ease-pour)] group-hover:scale-[1.04]"
                />
                <div className="mt-4 flex items-baseline justify-between gap-4">
                  <h2 className={i === 0 ? "text-5xl" : "text-3xl"}><span className="link-underline">{d.title}</span></h2>
                  <span className="shrink-0 text-sm text-roast">{d.category}</span>
                </div>
                <p className="mt-2 max-w-md text-[0.975rem] text-charcoal/75">{d.excerpt}</p>
                {d.beverage?.ratio && <p className="mt-3 text-sm font-medium text-espresso">{d.beverage.ratio}</p>}
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
