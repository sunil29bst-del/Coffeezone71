"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import type { ArticleCard } from "@/lib/content";
import { sections } from "@/lib/site";
import { StoryCard } from "./ArticleCard";

export function BlogBrowser({ articles, topics }: { articles: ArticleCard[]; topics: string[] }) {
  const params = useSearchParams();
  const router = useRouter();
  const [q, setQ] = useState(params.get("q") ?? "");
  const [topic, setTopic] = useState(params.get("topic") ?? "All");

  // Keep the URL shareable without adding history entries on every keystroke.
  useEffect(() => {
    const t = setTimeout(() => {
      const sp = new URLSearchParams();
      if (q) sp.set("q", q);
      if (topic !== "All") sp.set("topic", topic);
      const s = sp.toString();
      router.replace(s ? `/blog?${s}` : "/blog", { scroll: false });
    }, 300);
    return () => clearTimeout(t);
  }, [q, topic, router]);

  const results = useMemo(() => {
    const terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    return articles.filter((a) => {
      if (topic !== "All" && a.category !== topic && !a.tags.includes(topic.toLowerCase())) return false;
      if (!terms.length) return true;
      const hay = `${a.title} ${a.excerpt} ${a.category} ${a.tags.join(" ")} ${sections[a.section].label}`.toLowerCase();
      return terms.every((t) => hay.includes(t));
    });
  }, [articles, q, topic]);

  return (
    <div>
      <div id="search" className="scroll-mt-28">
        <label htmlFor="blog-search" className="block font-display text-3xl text-espresso">Search every article</label>
        <div className="relative mt-4 max-w-2xl">
          <svg className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-roast" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" aria-hidden="true">
            <circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" strokeLinecap="round" />
          </svg>
          <input
            id="blog-search"
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Try “latte art”, “cold brew” or “grinder”"
            className="field !min-h-14 !rounded-full !pl-12 text-lg"
          />
        </div>
      </div>

      <div role="group" aria-label="Filter by topic" className="-mx-4 mt-6 flex gap-2 overflow-x-auto px-4 pb-2 sm:mx-0 sm:flex-wrap sm:overflow-visible sm:px-0">
        {["All", ...topics, ...(topic !== "All" && !topics.includes(topic) ? [topic] : [])].map((t) => (
          <button
            key={t}
            type="button"
            aria-pressed={topic === t}
            onClick={() => setTopic(t)}
            className={`inline-flex min-h-10 shrink-0 items-center rounded-full border px-4 text-sm font-medium transition-colors ${
              topic === t ? "border-espresso bg-espresso text-cream" : "border-espresso/20 bg-white text-espresso hover:border-espresso"
            }`}
          >
            {t}
          </button>
        ))}
      </div>

      <p className="mt-8 text-sm text-roast" aria-live="polite">
        {results.length === articles.length ? `${results.length} articles` : `${results.length} of ${articles.length} articles`}
      </p>

      {results.length ? (
        <div className="mt-6 grid gap-x-10 gap-y-14 sm:grid-cols-2 lg:grid-cols-3">
          {results.map((a) => <StoryCard key={a.id} a={a} />)}
        </div>
      ) : (
        <div className="mt-6 rounded-[4px] border border-dashed border-espresso/25 p-10 text-center">
          <p className="font-display text-2xl text-espresso">No articles match “{q}”{topic !== "All" ? ` in ${topic}` : ""}.</p>
          <p className="mt-2 text-charcoal/75">Try a shorter search or another topic.</p>
          <button type="button" onClick={() => { setQ(""); setTopic("All"); }} className="btn btn-ghost mt-6">Clear search</button>
        </div>
      )}
    </div>
  );
}
