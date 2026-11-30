import Link from "next/link";
import { notFound } from "next/navigation";
import { deleteArticleAction } from "@/app/admin/actions";
import { ArticleEditor } from "@/components/admin/ArticleEditor";
import { articleUrl } from "@/lib/content";
import { getAllArticles, getArticleById } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function EditArticle({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<{ saved?: string }> }) {
  const [{ id }, sp] = await Promise.all([params, searchParams]);
  const article = await getArticleById(decodeURIComponent(id));
  if (!article) notFound();
  const categories = Array.from(new Set((await getAllArticles({ includeDrafts: true })).map((a) => a.category))).sort();
  return (
    <>
      {sp.saved && <p role="status" className="mb-6 rounded-md bg-[#e3efe3] px-4 py-3 text-sm text-[#24502b]">Saved. You can keep editing.</p>}
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <h1 className="text-4xl">Edit article</h1>
        {article.status === "published" && (
          <Link href={articleUrl(article)} target="_blank" className="font-medium text-espresso underline underline-offset-4">View on site</Link>
        )}
      </div>
      <ArticleEditor article={article} categories={categories} />
      <form action={deleteArticleAction} className="mt-12 border-t border-line pt-6">
        <input type="hidden" name="id" value={article.id} />
        <details>
          <summary className="cursor-pointer text-sm font-medium text-[#7a2614]">Delete this article</summary>
          <p className="mt-3 text-sm text-charcoal/80">This permanently removes the article from the site. It can&apos;t be undone.</p>
          <button className="btn mt-3 bg-[#7a2614] text-white hover:bg-[#5c1c0f]">Delete article</button>
        </details>
      </form>
    </>
  );
}
