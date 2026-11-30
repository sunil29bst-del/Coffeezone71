import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { ArticleView } from "@/components/ArticleView";
import { articleUrl } from "./content";
import { getArticle, getArticles, getRelated } from "./store";
import type { Section } from "./types";

type Props = { params: Promise<{ slug: string }> };

// Shared implementation for /blog/[slug], /knowledge/[slug], /academy/[slug], /beverages/[slug].
export function articleRoute(section: Section) {
  async function generateStaticParams() {
    return (await getArticles(section)).map((a) => ({ slug: a.slug }));
  }

  async function generateMetadata({ params }: Props): Promise<Metadata> {
    const a = await getArticle(section, (await params).slug);
    if (!a) return {};
    return {
      title: a.title,
      description: a.excerpt,
      keywords: a.tags,
      alternates: { canonical: articleUrl(a) },
      openGraph: {
        type: "article",
        title: a.title,
        description: a.excerpt,
        url: articleUrl(a),
        publishedTime: a.publishedAt,
        modifiedTime: a.updatedAt,
        authors: ["Sunil"],
        images: [{ url: a.cover, alt: a.coverAlt || a.title }],
      },
      twitter: { card: "summary_large_image", title: a.title, description: a.excerpt, images: [a.cover] },
    };
  }

  async function Page({ params }: Props) {
    const a = await getArticle(section, (await params).slug);
    if (!a) notFound();
    const related = await getRelated(a);
    let prev, next;
    if (section === "knowledge" || section === "academy") {
      const list = await getArticles(section);
      const i = list.findIndex((x) => x.id === a.id);
      prev = list[i - 1];
      next = list[i + 1];
    }
    return <ArticleView article={a} related={related} prev={prev} next={next} />;
  }

  return { generateStaticParams, generateMetadata, Page };
}
