import type { MetadataRoute } from "next";
import { articleUrl } from "@/lib/content";
import { site } from "@/lib/site";
import { getAllArticles } from "@/lib/store";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const now = new Date();
  const pages = ["", "/knowledge", "/academy", "/beverages", "/blog", "/videos", "/about", "/contact"].map((p) => ({
    url: `${site.url}${p}`,
    lastModified: now,
    changeFrequency: "weekly" as const,
    priority: p === "" ? 1 : 0.8,
  }));
  const articles = (await getAllArticles()).map((a) => ({
    url: `${site.url}${articleUrl(a)}`,
    lastModified: new Date(a.updatedAt),
    changeFrequency: "monthly" as const,
    priority: 0.7,
    images: [a.cover],
  }));
  return [...pages, ...articles];
}
