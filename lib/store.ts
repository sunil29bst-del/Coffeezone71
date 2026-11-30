import "server-only";
import { promises as fs } from "fs";
import path from "path";
import type { Article, Message, Section, Subscriber, Video } from "./types";

// A small file-based content store. Content lives in /data as JSON so it can be
// versioned in git, edited from the admin dashboard, and swapped for a headless
// CMS or database later by replacing only this file.
const DATA_DIR = process.env.DATA_DIR || path.join(process.cwd(), "data");

async function readJson<T>(file: string, fallback: T): Promise<T> {
  try {
    return JSON.parse(await fs.readFile(path.join(DATA_DIR, file), "utf8")) as T;
  } catch {
    return fallback;
  }
}

async function writeJson(file: string, data: unknown) {
  await fs.mkdir(DATA_DIR, { recursive: true });
  const target = path.join(DATA_DIR, file);
  const tmp = `${target}.${process.pid}.tmp`;
  await fs.writeFile(tmp, JSON.stringify(data, null, 2) + "\n", "utf8");
  await fs.rename(tmp, target);
}

const byDateDesc = (a: Article, b: Article) => b.publishedAt.localeCompare(a.publishedAt);

export async function getAllArticles(opts: { includeDrafts?: boolean } = {}) {
  const all = await readJson<Article[]>("articles.json", []);
  return all.filter((a) => opts.includeDrafts || a.status === "published").sort(byDateDesc);
}

export async function getArticles(section: Section) {
  const list = (await getAllArticles()).filter((a) => a.section === section);
  if (section === "knowledge" || section === "academy" || section === "beverage") {
    return list.sort((a, b) => (a.order ?? 99) - (b.order ?? 99));
  }
  return list;
}

export async function getArticle(section: Section, slug: string) {
  return (await getAllArticles()).find((a) => a.section === section && a.slug === slug);
}

export async function getArticleById(id: string) {
  return (await getAllArticles({ includeDrafts: true })).find((a) => a.id === id);
}

export async function getRelated(article: Article, limit = 3) {
  const all = await getAllArticles();
  const score = (a: Article) =>
    (a.category === article.category ? 3 : 0) +
    (a.section === article.section ? 1 : 0) +
    a.tags.filter((t) => article.tags.includes(t)).length;
  return all
    .filter((a) => a.id !== article.id)
    .map((a) => ({ a, s: score(a) }))
    .sort((x, y) => y.s - x.s)
    .slice(0, limit)
    .map((x) => x.a);
}

export async function saveArticle(article: Article) {
  const all = await readJson<Article[]>("articles.json", []);
  const clash = all.find((a) => a.slug === article.slug && a.section === article.section && a.id !== article.id);
  if (clash) throw new Error(`Another ${article.section} article already uses the address "${article.slug}".`);
  const i = all.findIndex((a) => a.id === article.id);
  if (i >= 0) all[i] = article;
  else all.push(article);
  await writeJson("articles.json", all);
}

export async function deleteArticle(id: string) {
  const all = await readJson<Article[]>("articles.json", []);
  await writeJson("articles.json", all.filter((a) => a.id !== id));
}

export async function getVideos() {
  const v = await readJson<Video[]>("videos.json", []);
  return v.sort((a, b) => b.publishedAt.localeCompare(a.publishedAt));
}

export async function saveVideos(videos: Video[]) {
  await writeJson("videos.json", videos);
}

export async function addSubscriber(email: string) {
  const list = await readJson<Subscriber[]>("subscribers.json", []);
  if (list.some((s) => s.email.toLowerCase() === email.toLowerCase())) return false;
  list.push({ email, createdAt: new Date().toISOString() });
  await writeJson("subscribers.json", list);
  return true;
}

export const getSubscribers = () => readJson<Subscriber[]>("subscribers.json", []);

export async function addMessage(m: Omit<Message, "id" | "createdAt">) {
  const list = await readJson<Message[]>("messages.json", []);
  list.unshift({ ...m, id: crypto.randomUUID(), createdAt: new Date().toISOString() });
  await writeJson("messages.json", list);
}

export const getMessages = () => readJson<Message[]>("messages.json", []);

export async function deleteMessage(id: string) {
  const list = await readJson<Message[]>("messages.json", []);
  await writeJson("messages.json", list.filter((m) => m.id !== id));
}
