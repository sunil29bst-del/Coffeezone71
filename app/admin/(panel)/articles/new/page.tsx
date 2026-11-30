import { ArticleEditor } from "@/components/admin/ArticleEditor";
import { getAllArticles } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function NewArticle() {
  const categories = Array.from(new Set((await getAllArticles({ includeDrafts: true })).map((a) => a.category))).sort();
  return (
    <>
      <h1 className="mb-8 text-4xl">New article</h1>
      <ArticleEditor categories={categories} />
    </>
  );
}
