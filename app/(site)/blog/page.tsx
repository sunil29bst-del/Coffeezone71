import type { Metadata } from "next";
import { Suspense } from "react";
import { LeadStory, StoryRow } from "@/components/ArticleCard";
import { BlogBrowser } from "@/components/BlogBrowser";
import { PageIntro } from "@/components/PageIntro";
import { toCard } from "@/lib/content";
import { getAllArticles } from "@/lib/store";

export const metadata: Metadata = {
  title: "Coffee Blog",
  description: "Coffee stories, brewing guides, espresso troubleshooting, latte art tips and coffee culture from a working barista.",
  alternates: { canonical: "/blog" },
};

export default async function BlogPage() {
  const all = await getAllArticles();
  const posts = all.filter((a) => a.section === "blog");
  const featured = posts.find((p) => p.featured) ?? posts[0];
  const latest = posts.filter((p) => p.id !== featured.id).slice(0, 4);
  const trending = all.filter((a) => a.trending).slice(0, 5);

  // Topic chips: blog categories first, then the largest knowledge areas.
  const topics = Array.from(new Set([...posts.map((p) => p.category), "Latte Art", "Espresso Extraction", "Milk Steaming Techniques", "Coffee Origins & Beans"]));

  return (
    <>
      <PageIntro title="The Coffee Blog" lede="Brewing guides, espresso fixes, latte art and stories from coffee cultures around the world." />

      <section className="wrap pb-16">
        <LeadStory a={toCard(featured)} />
      </section>

      <section className="wrap grid gap-14 border-t border-line py-16 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <h2 className="text-3xl sm:text-4xl">Latest posts</h2>
          <div className="mt-4">{latest.map((p) => <StoryRow key={p.id} a={toCard(p)} />)}</div>
        </div>
        <div className="lg:col-span-4 lg:col-start-9">
          <h2 className="text-3xl sm:text-4xl">Trending</h2>
          <div className="mt-4">{trending.map((p, i) => <StoryRow key={p.id} a={toCard(p)} index={i} />)}</div>
        </div>
      </section>

      <section className="border-t border-line bg-white/50 py-16 lg:py-24">
        <div className="wrap">
          <Suspense>
            <BlogBrowser articles={all.map(toCard)} topics={topics} />
          </Suspense>
        </div>
      </section>
    </>
  );
}
