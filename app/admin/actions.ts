"use server";

import { promises as fs } from "fs";
import path from "path";
import { revalidatePath } from "next/cache";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { adminPassword, isValidSession, sessionToken, SESSION_COOKIE } from "@/lib/auth";
import { slugify } from "@/lib/content";
import { deleteArticle, deleteMessage, getArticleById, getVideos, saveArticle, saveVideos } from "@/lib/store";
import type { Article, Level, Section, Video } from "@/lib/types";
import { UPLOAD_DIR } from "@/lib/uploads";

async function requireAdmin() {
  const c = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!(await isValidSession(c))) redirect("/admin/login");
}

const refresh = () => revalidatePath("/", "layout");

export type ActionState = { ok: boolean; message: string; id?: string } | null;

export async function login(_: ActionState, form: FormData): Promise<ActionState> {
  const pw = adminPassword();
  if (!pw) return { ok: false, message: "Sign-in is turned off. Set ADMIN_PASSWORD in the server environment, then restart." };
  if (String(form.get("password") || "") !== pw) return { ok: false, message: "That password is incorrect. Try again." };
  (await cookies()).set(SESSION_COOKIE, (await sessionToken())!, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production",
    path: "/",
    maxAge: 60 * 60 * 24 * 14,
  });
  const next = String(form.get("next") || "/admin");
  redirect(next.startsWith("/admin") ? next : "/admin");
}

export async function logout() {
  (await cookies()).delete(SESSION_COOKIE);
  redirect("/admin/login");
}

const lines = (v: FormDataEntryValue | null) =>
  String(v || "").split("\n").map((s) => s.trim()).filter(Boolean);

export async function saveArticleAction(_: ActionState, form: FormData): Promise<ActionState> {
  await requireAdmin();
  const id = String(form.get("id") || "");
  const existing = id ? await getArticleById(id) : undefined;
  const section = String(form.get("section")) as Section;
  const title = String(form.get("title") || "").trim();
  const slug = slugify(String(form.get("slug") || "") || title);
  const body = String(form.get("body") || "").trim();
  const cover = String(form.get("cover") || "").trim();

  if (!title) return { ok: false, message: "Add a title before saving." };
  if (!slug) return { ok: false, message: "Add a web address (slug) using letters and numbers." };
  if (!body) return { ok: false, message: "The article body is empty. Write something before saving." };
  if (!cover) return { ok: false, message: "Add a cover image: upload one or paste an image URL." };

  const now = new Date().toISOString();
  const status = form.get("intent") === "draft" ? "draft" : "published";
  const ingredients = lines(form.get("ingredients"));
  const article: Article = {
    id: existing?.id ?? `${section}-${slug}-${Date.now().toString(36)}`,
    slug,
    section,
    title,
    excerpt: String(form.get("excerpt") || "").trim(),
    body,
    category: String(form.get("category") || "").trim() || "General",
    cover,
    coverAlt: String(form.get("coverAlt") || "").trim() || title,
    videoId: parseYouTubeId(String(form.get("videoId") || "")) || undefined,
    level: section === "academy" ? ((String(form.get("level")) || "Beginner") as Level) : undefined,
    order: form.get("order") ? Number(form.get("order")) : existing?.order,
    tags: String(form.get("tags") || "").split(",").map((t) => t.trim().toLowerCase()).filter(Boolean),
    featured: form.get("featured") === "on",
    trending: form.get("trending") === "on",
    status,
    publishedAt: form.get("publishedAt") ? new Date(String(form.get("publishedAt"))).toISOString() : existing?.publishedAt ?? now,
    updatedAt: now,
    beverage:
      section === "beverage"
        ? {
            ingredients,
            ratio: String(form.get("ratio") || "").trim() || undefined,
            cup: String(form.get("cup") || "").trim() || undefined,
            time: String(form.get("time") || "").trim() || undefined,
            facts: lines(form.get("facts")),
          }
        : undefined,
  };

  try {
    await saveArticle(article);
  } catch (e) {
    return { ok: false, message: (e as Error).message };
  }
  refresh();
  return { ok: true, id: article.id, message: status === "published" ? "Published. The article is live on the site." : "Draft saved. It is not visible on the site yet." };
}

export async function deleteArticleAction(form: FormData) {
  await requireAdmin();
  await deleteArticle(String(form.get("id")));
  refresh();
  redirect("/admin?deleted=1");
}

export async function uploadImage(form: FormData): Promise<{ url?: string; error?: string }> {
  await requireAdmin();
  const file = form.get("file");
  if (!(file instanceof File) || file.size === 0) return { error: "Choose an image to upload." };
  const ext = path.extname(file.name).toLowerCase();
  if (![".jpg", ".jpeg", ".png", ".webp", ".avif"].includes(ext)) return { error: "Upload a JPG, PNG, WebP or AVIF image." };
  if (file.size > 8 * 1024 * 1024) return { error: "That image is larger than 8 MB. Resize it and try again." };
  const name = `${slugify(path.basename(file.name, ext)) || "image"}-${Date.now().toString(36)}${ext}`;
  await fs.mkdir(UPLOAD_DIR, { recursive: true });
  await fs.writeFile(path.join(UPLOAD_DIR, name), Buffer.from(await file.arrayBuffer()));
  return { url: `/uploads/${name}` };
}

function parseYouTubeId(input: string) {
  const s = input.trim();
  if (/^[\w-]{11}$/.test(s)) return s;
  const m = s.match(/(?:v=|youtu\.be\/|shorts\/|embed\/|live\/)([\w-]{11})/);
  return m ? m[1] : "";
}

export async function addVideoAction(_: ActionState, form: FormData): Promise<ActionState> {
  await requireAdmin();
  const id = parseYouTubeId(String(form.get("url") || ""));
  if (!id) return { ok: false, message: "Paste a YouTube link, like https://youtube.com/shorts/… or https://youtu.be/…" };
  const title = String(form.get("title") || "").trim();
  if (!title) return { ok: false, message: "Add a title for the video." };
  const videos = await getVideos();
  if (videos.some((v) => v.id === id)) return { ok: false, message: "This video is already in the library." };
  const url = String(form.get("url"));
  const video: Video = {
    id,
    title,
    kind: form.get("kind") === "short" || url.includes("/shorts/") ? "short" : "long",
    category: String(form.get("category") || "Education") as Video["category"],
    publishedAt: new Date().toISOString(),
    duration: String(form.get("duration") || "").trim() || undefined,
    featured: form.get("featured") === "on",
  };
  await saveVideos([video, ...videos]);
  refresh();
  return { ok: true, message: `Added “${title}” to the video library.` };
}

export async function removeVideoAction(form: FormData) {
  await requireAdmin();
  const id = String(form.get("id"));
  await saveVideos((await getVideos()).filter((v) => v.id !== id));
  refresh();
}

export async function toggleVideoFeatured(form: FormData) {
  await requireAdmin();
  const id = String(form.get("id"));
  await saveVideos((await getVideos()).map((v) => (v.id === id ? { ...v, featured: !v.featured } : v)));
  refresh();
}

export async function deleteMessageAction(form: FormData) {
  await requireAdmin();
  await deleteMessage(String(form.get("id")));
  revalidatePath("/admin/inbox");
}
