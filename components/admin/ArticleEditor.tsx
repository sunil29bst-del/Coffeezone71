"use client";

import { marked } from "marked";
import { useRouter } from "next/navigation";
import { startTransition, useActionState, useEffect, useRef, useState } from "react";
import { saveArticleAction, uploadImage, type ActionState } from "@/app/admin/actions";
import { sections, levels } from "@/lib/site";
import type { Article, Section } from "@/lib/types";

const slugify = (s: string) =>
  s.toLowerCase().normalize("NFKD").replace(/[^\w\s-]/g, "").trim().replace(/[\s_]+/g, "-").replace(/-+/g, "-").slice(0, 80);

const label = "mb-1.5 block text-sm font-semibold text-espresso";
const hint = "mt-1.5 text-xs text-roast";

export function ArticleEditor({ article, categories }: { article?: Article; categories: string[] }) {
  const router = useRouter();
  const [state, action, pending] = useActionState<ActionState, FormData>(saveArticleAction, null);
  const [section, setSection] = useState<Section>(article?.section ?? "blog");
  const [title, setTitle] = useState(article?.title ?? "");
  const [slug, setSlug] = useState(article?.slug ?? "");
  const [slugTouched, setSlugTouched] = useState(!!article);
  const [cover, setCover] = useState(article?.cover ?? "");
  const [body, setBody] = useState(article?.body ?? "");
  const [tab, setTab] = useState<"write" | "preview">("write");
  const [upload, setUpload] = useState<{ busy: boolean; error?: string }>({ busy: false });
  const fileRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (state?.ok && state.id && !article) router.replace(`/admin/articles/${state.id}?saved=1`);
  }, [state, article, router]);

  async function onFile(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    if (!f) return;
    setUpload({ busy: true });
    const fd = new FormData();
    fd.set("file", f);
    const res = await uploadImage(fd);
    if (res.url) setCover(res.url);
    setUpload({ busy: false, error: res.error });
    if (fileRef.current) fileRef.current.value = "";
  }

  const words = body.split(/\s+/).filter(Boolean).length;

  return (
    <form
      // Submit manually so React doesn't reset the fields (keeps edits if a save fails).
      onSubmit={(e) => {
        e.preventDefault();
        const fd = new FormData(e.currentTarget, (e.nativeEvent as SubmitEvent).submitter);
        startTransition(() => action(fd));
      }}
      className="grid gap-8 lg:grid-cols-[1fr_20rem]"
    >
      <input type="hidden" name="id" value={article?.id ?? ""} />

      <div className="space-y-6">
        <div>
          <label htmlFor="title" className={label}>Title</label>
          <input
            id="title" name="title" required value={title}
            onChange={(e) => { setTitle(e.target.value); if (!slugTouched) setSlug(slugify(e.target.value)); }}
            className="field font-display !text-2xl"
          />
        </div>
        <div>
          <label htmlFor="slug" className={label}>Web address</label>
          <div className="flex items-center rounded-lg border border-line bg-white focus-within:border-espresso">
            <span className="whitespace-nowrap pl-4 text-sm text-roast">{sections[section].base}/</span>
            <input id="slug" name="slug" value={slug} onChange={(e) => { setSlug(e.target.value); setSlugTouched(true); }} className="min-h-12 w-full rounded-lg bg-transparent px-1 outline-none" />
          </div>
        </div>
        <div>
          <label htmlFor="excerpt" className={label}>Summary</label>
          <textarea id="excerpt" name="excerpt" rows={2} defaultValue={article?.excerpt} className="field resize-y" />
          <p className={hint}>Shown on article cards and in Google results. Aim for 1–2 sentences.</p>
        </div>

        <div>
          <div className="mb-1.5 flex items-center justify-between">
            <span className={label + " !mb-0"} id="body-label">Article</span>
            <div role="tablist" aria-labelledby="body-label" className="flex rounded-full border border-line bg-white p-0.5 text-sm">
              {(["write", "preview"] as const).map((t) => (
                <button key={t} type="button" role="tab" aria-selected={tab === t} onClick={() => setTab(t)}
                  className={`rounded-full px-3.5 py-1.5 font-medium capitalize ${tab === t ? "bg-espresso text-cream" : "text-roast"}`}>
                  {t}
                </button>
              ))}
            </div>
          </div>
          <textarea
            name="body" value={body} onChange={(e) => setBody(e.target.value)} rows={24} aria-labelledby="body-label"
            className={`field resize-y font-mono text-[0.9rem] leading-relaxed ${tab === "preview" ? "hidden" : ""}`}
            placeholder={"Write in Markdown.\n\n## A heading\n\nA paragraph with **bold** text.\n\n- A list item\n1. A numbered step"}
          />
          {tab === "preview" && (
            <div className="prose-coffee min-h-[24rem] rounded-lg border border-line bg-white p-6" dangerouslySetInnerHTML={{ __html: marked.parse(body || "*Nothing to preview yet.*", { async: false }) as string }} />
          )}
          <p className={hint}>
            {words} words, about {Math.max(1, Math.round(words / 220))} min read. Use ## for headings, **bold**, - for lists and | for tables.
          </p>
        </div>

        {section === "beverage" && (
          <fieldset className="space-y-5 rounded-lg border border-line bg-white p-5">
            <legend className="px-1 font-display text-xl text-espresso">Recipe card</legend>
            <div>
              <label htmlFor="ingredients" className={label}>Ingredients</label>
              <textarea id="ingredients" name="ingredients" rows={4} defaultValue={article?.beverage?.ingredients.join("\n")} className="field" />
              <p className={hint}>One ingredient per line.</p>
            </div>
            <div className="grid gap-4 sm:grid-cols-3">
              <div><label htmlFor="ratio" className={label}>Ratio</label><input id="ratio" name="ratio" defaultValue={article?.beverage?.ratio} className="field" /></div>
              <div><label htmlFor="cup" className={label}>Cup</label><input id="cup" name="cup" defaultValue={article?.beverage?.cup} className="field" /></div>
              <div><label htmlFor="time" className={label}>Time</label><input id="time" name="time" defaultValue={article?.beverage?.time} className="field" /></div>
            </div>
            <div>
              <label htmlFor="facts" className={label}>Interesting facts</label>
              <textarea id="facts" name="facts" rows={4} defaultValue={article?.beverage?.facts.join("\n")} className="field" />
              <p className={hint}>One fact per line.</p>
            </div>
          </fieldset>
        )}
      </div>

      <aside className="space-y-6">
        <div className="space-y-3 rounded-lg border border-line bg-white p-5 lg:sticky lg:top-6">
          {state && (
            <p role={state.ok ? "status" : "alert"} className={`rounded-md px-3 py-2 text-sm ${state.ok ? "bg-[#e3efe3] text-[#24502b]" : "bg-[#f7e1dc] text-[#7a2614]"}`}>
              {state.message}
            </p>
          )}
          <button name="intent" value="publish" disabled={pending} className="btn btn-primary w-full disabled:opacity-60">
            {pending ? "Saving…" : article?.status === "published" ? "Update article" : "Publish"}
          </button>
          <button name="intent" value="draft" disabled={pending} className="btn btn-ghost w-full disabled:opacity-60">Save as draft</button>
          {article && <p className="text-center text-xs text-roast">Status: {article.status === "published" ? "Published" : "Draft"}</p>}
        </div>

        <div className="space-y-5 rounded-lg border border-line bg-white p-5">
          <div>
            <label htmlFor="section" className={label}>Section</label>
            <select id="section" name="section" value={section} onChange={(e) => setSection(e.target.value as Section)} className="field">
              {(Object.keys(sections) as Section[]).map((s) => <option key={s} value={s}>{sections[s].label}</option>)}
            </select>
          </div>
          <div>
            <label htmlFor="category" className={label}>Topic</label>
            <input id="category" name="category" list="cats" defaultValue={article?.category} className="field" />
            <datalist id="cats">{categories.map((c) => <option key={c} value={c} />)}</datalist>
          </div>
          {section === "academy" && (
            <div>
              <label htmlFor="level" className={label}>Level</label>
              <select id="level" name="level" defaultValue={article?.level ?? "Beginner"} className="field">
                {levels.map((l) => <option key={l}>{l}</option>)}
              </select>
            </div>
          )}
          {section !== "blog" && (
            <div>
              <label htmlFor="order" className={label}>Position in list</label>
              <input id="order" name="order" type="number" min={1} defaultValue={article?.order} className="field" />
            </div>
          )}
          <div>
            <label htmlFor="tags" className={label}>Tags</label>
            <input id="tags" name="tags" defaultValue={article?.tags.join(", ")} className="field" />
            <p className={hint}>Separate with commas.</p>
          </div>
          <div>
            <label htmlFor="publishedAt" className={label}>Publish date</label>
            <input id="publishedAt" name="publishedAt" type="date" defaultValue={(article?.publishedAt ?? new Date().toISOString()).slice(0, 10)} className="field" />
          </div>
          <label className="flex items-center gap-3 text-sm"><input type="checkbox" name="featured" defaultChecked={article?.featured} className="h-4 w-4 accent-[#3b2418]" /> Featured on home and blog</label>
          <label className="flex items-center gap-3 text-sm"><input type="checkbox" name="trending" defaultChecked={article?.trending} className="h-4 w-4 accent-[#3b2418]" /> Show in Trending</label>
        </div>

        <div className="space-y-4 rounded-lg border border-line bg-white p-5">
          <p className={label}>Cover image</p>
          {cover ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img src={cover} alt="" className="aspect-video w-full rounded-md object-cover" />
          ) : (
            <div className="grid aspect-video place-items-center rounded-md border border-dashed border-line text-sm text-roast">No image yet</div>
          )}
          <input ref={fileRef} type="file" accept="image/jpeg,image/png,image/webp,image/avif" onChange={onFile} className="sr-only" id="cover-file" />
          <label htmlFor="cover-file" className="btn btn-ghost w-full cursor-pointer">{upload.busy ? "Uploading…" : "Upload image"}</label>
          {upload.error && <p role="alert" className="text-sm text-red-800">{upload.error}</p>}
          <div>
            <label htmlFor="cover" className="mb-1.5 block text-xs font-semibold text-roast">Or paste an image URL</label>
            <input id="cover" name="cover" value={cover} onChange={(e) => setCover(e.target.value)} className="field text-sm" />
          </div>
          <div>
            <label htmlFor="coverAlt" className="mb-1.5 block text-xs font-semibold text-roast">Image description (for accessibility)</label>
            <input id="coverAlt" name="coverAlt" defaultValue={article?.coverAlt} className="field text-sm" />
          </div>
        </div>

        <div className="rounded-lg border border-line bg-white p-5">
          <label htmlFor="videoId" className={label}>YouTube video</label>
          <input id="videoId" name="videoId" defaultValue={article?.videoId} placeholder="Paste a YouTube link" className="field text-sm" />
          <p className={hint}>Shown as a playable video at the end of the article.</p>
        </div>
      </aside>
    </form>
  );
}
