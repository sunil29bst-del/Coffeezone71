import { articleUrl } from "@/lib/content";
import { site } from "@/lib/site";
import { getAllArticles } from "@/lib/store";

const esc = (s: string) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

export async function GET() {
  const items = (await getAllArticles()).slice(0, 30).map((a) => `
    <item>
      <title>${esc(a.title)}</title>
      <link>${site.url}${articleUrl(a)}</link>
      <guid>${site.url}${articleUrl(a)}</guid>
      <pubDate>${new Date(a.publishedAt).toUTCString()}</pubDate>
      <category>${esc(a.category)}</category>
      <description>${esc(a.excerpt)}</description>
    </item>`).join("");
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>${site.name}</title><link>${site.url}</link><description>${esc(site.description)}</description><language>en</language>${items}
</channel></rss>`;
  return new Response(xml, { headers: { "Content-Type": "application/rss+xml; charset=utf-8", "Cache-Control": "s-maxage=3600" } });
}
