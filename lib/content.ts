import { marked } from "marked";
import { sections } from "./site";
import type { Article } from "./types";

export function readingTime(markdown: string) {
  const words = markdown.replace(/[#>*_`\-\[\]()!]/g, " ").split(/\s+/).filter(Boolean).length;
  return Math.max(1, Math.ceil(words / 200));
}

export function renderMarkdown(markdown: string) {
  return marked.parse(markdown, { async: false, gfm: true }) as string;
}

export function articleUrl(a: Pick<Article, "section" | "slug">) {
  return `${sections[a.section].base}/${a.slug}`;
}

export function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });
}

export function slugify(s: string) {
  return s
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^\w\s-]/g, "")
    .trim()
    .replace(/[\s_]+/g, "-")
    .replace(/-+/g, "-")
    .slice(0, 80);
}

// Lightweight shape sent to client components (no article bodies).
export type ArticleCard = Pick<
  Article,
  "id" | "slug" | "section" | "title" | "excerpt" | "category" | "cover" | "coverAlt" | "level" | "publishedAt" | "tags"
> & { minutes: number };

export function toCard(a: Article): ArticleCard {
  return {
    id: a.id,
    slug: a.slug,
    section: a.section,
    title: a.title,
    excerpt: a.excerpt,
    category: a.category,
    cover: a.cover,
    coverAlt: a.coverAlt,
    level: a.level,
    publishedAt: a.publishedAt,
    tags: a.tags,
    minutes: readingTime(a.body),
  };
}
