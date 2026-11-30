import Link from "next/link";
import { articleUrl, formatDate } from "@/lib/content";
import { sections } from "@/lib/site";
import { getAllArticles, getMessages, getSubscribers, getVideos } from "@/lib/store";
import type { Section } from "@/lib/types";

export const dynamic = "force-dynamic";

export default async function AdminHome({ searchParams }: { searchParams: Promise<{ section?: string; q?: string; deleted?: string }> }) {
  const sp = await searchParams;
  const all = await getAllArticles({ includeDrafts: true });
  const [videos, subs, msgs] = await Promise.all([getVideos(), getSubscribers(), getMessages()]);
  const section = (Object.keys(sections) as Section[]).includes(sp.section as Section) ? (sp.section as Section) : undefined;
  const q = (sp.q || "").toLowerCase();
  const list = all.filter((a) => (!section || a.section === section) && (!q || a.title.toLowerCase().includes(q)));

  const stats = [
    ["Published", all.filter((a) => a.status === "published").length],
    ["Drafts", all.filter((a) => a.status === "draft").length],
    ["Videos", videos.length],
    ["Subscribers", subs.length],
    ["Messages", msgs.length],
  ] as const;

  return (
    <>
      {sp.deleted && <p role="status" className="mb-6 rounded-md bg-espresso px-4 py-3 text-sm text-cream">Article deleted.</p>}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-4xl">Articles</h1>
        <Link href="/admin/articles/new" className="btn btn-primary">New article</Link>
      </div>

      <dl className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-5">
        {stats.map(([l, n]) => (
          <div key={l} className="rounded-md border border-line bg-white p-4">
            <dt className="text-sm text-roast">{l}</dt>
            <dd className="mt-1 font-display text-3xl text-espresso">{n}</dd>
          </div>
        ))}
      </dl>

      <form className="mt-8 flex flex-col gap-3 sm:flex-row" role="search">
        <label htmlFor="aq" className="sr-only">Search titles</label>
        <input id="aq" name="q" defaultValue={sp.q} placeholder="Search titles" className="field sm:max-w-xs" />
        <label htmlFor="asec" className="sr-only">Section</label>
        <select id="asec" name="section" defaultValue={section ?? ""} className="field sm:max-w-[14rem]">
          <option value="">All sections</option>
          {(Object.keys(sections) as Section[]).map((s) => <option key={s} value={s}>{sections[s].label}</option>)}
        </select>
        <button className="btn btn-ghost">Filter</button>
      </form>

      <div className="mt-6 overflow-x-auto rounded-md border border-line bg-white">
        <table className="w-full min-w-[44rem] text-left text-sm">
          <thead className="border-b border-line bg-cream/60 text-roast">
            <tr>
              <th className="px-4 py-3 font-semibold">Title</th>
              <th className="px-4 py-3 font-semibold">Section</th>
              <th className="px-4 py-3 font-semibold">Status</th>
              <th className="px-4 py-3 font-semibold">Published</th>
              <th className="px-4 py-3"><span className="sr-only">Actions</span></th>
            </tr>
          </thead>
          <tbody>
            {list.map((a) => (
              <tr key={a.id} className="border-b border-line last:border-0">
                <td className="px-4 py-3">
                  <Link href={`/admin/articles/${a.id}`} className="font-medium text-espresso hover:underline">{a.title}</Link>
                  <span className="mt-0.5 block text-xs text-roast">
                    {a.category}{a.featured ? ", featured" : ""}{a.trending ? ", trending" : ""}
                  </span>
                </td>
                <td className="px-4 py-3 text-charcoal/80">{sections[a.section].label}</td>
                <td className="px-4 py-3">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${a.status === "published" ? "bg-[#e3efe3] text-[#24502b]" : "bg-[#f3e6cf] text-[#6b4a12]"}`}>
                    {a.status === "published" ? "Published" : "Draft"}
                  </span>
                </td>
                <td className="px-4 py-3 text-charcoal/80">{formatDate(a.publishedAt)}</td>
                <td className="px-4 py-3 text-right">
                  <Link href={`/admin/articles/${a.id}`} className="font-medium text-espresso hover:underline">Edit</Link>
                  {a.status === "published" && (
                    <Link href={articleUrl(a)} target="_blank" className="ml-4 text-roast hover:underline">View</Link>
                  )}
                </td>
              </tr>
            ))}
            {list.length === 0 && (
              <tr><td colSpan={5} className="px-4 py-10 text-center text-roast">No articles match. Clear the filter or write a new article.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
