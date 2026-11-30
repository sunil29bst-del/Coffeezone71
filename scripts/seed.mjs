// Generates data/articles.json and data/videos.json from the seed files.
// Run with: npm run seed   (this overwrites existing content in data/)
import { writeFileSync, mkdirSync, existsSync } from "fs";
import { knowledge } from "./seed/knowledge.mjs";
import { academy } from "./seed/academy.mjs";
import { beverages } from "./seed/beverages.mjs";
import { blog } from "./seed/blog.mjs";
import { videos } from "./seed/videos.mjs";

if (existsSync("data/articles.json") && !process.argv.includes("--force")) {
  console.log("data/articles.json already exists. Run `npm run seed -- --force` to overwrite it.");
  process.exit(0);
}

const thumb = (id) => `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`;
let n = 0;
const build = (section) => (s) => ({
  id: `${section}-${s.slug}`,
  slug: s.slug,
  section,
  title: s.title,
  excerpt: s.excerpt,
  body: s.body.trim(),
  category: s.category,
  cover: thumb(s.cover || s.video),
  coverAlt: s.title,
  videoId: s.video,
  level: s.level,
  order: s.order,
  tags: s.tags || [],
  featured: !!s.featured,
  trending: !!s.trending,
  status: "published",
  publishedAt: new Date(`${s.date}T08:00:00Z`).toISOString(),
  updatedAt: new Date(`${s.date}T08:00:00Z`).toISOString(),
  beverage: s.beverage,
  _n: n++,
});

const articles = [
  ...knowledge.map(build("knowledge")),
  ...academy.map(build("academy")),
  ...beverages.map(build("beverage")),
  ...blog.map(build("blog")),
].map(({ _n, ...a }) => a);

mkdirSync("data", { recursive: true });
writeFileSync("data/articles.json", JSON.stringify(articles, null, 2) + "\n");
writeFileSync("data/videos.json", JSON.stringify(videos, null, 2) + "\n");
for (const f of ["subscribers.json", "messages.json"]) {
  if (!existsSync(`data/${f}`)) writeFileSync(`data/${f}`, "[]\n");
}
console.log(`Seeded ${articles.length} articles and ${videos.length} videos.`);
