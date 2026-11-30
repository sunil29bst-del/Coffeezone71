import Image from "next/image";
import { removeVideoAction, toggleVideoFeatured } from "@/app/admin/actions";
import { AddVideoForm } from "@/components/admin/AddVideoForm";
import { formatDate } from "@/lib/content";
import { getVideos } from "@/lib/store";

export const dynamic = "force-dynamic";

export default async function AdminVideos() {
  const videos = await getVideos();
  return (
    <>
      <h1 className="text-4xl">Videos</h1>
      <p className="mt-2 text-roast">Add a YouTube video and it appears in the Video Library straight away. Featured videos lead the home and video pages.</p>
      <AddVideoForm />
      <ul className="mt-10 divide-y divide-line rounded-md border border-line bg-white">
        {videos.map((v) => (
          <li key={v.id} className="flex flex-wrap items-center gap-4 p-4">
            <div className="relative aspect-video w-32 shrink-0 overflow-hidden rounded bg-charcoal">
              <Image src={`https://i.ytimg.com/vi/${v.id}/mqdefault.jpg`} alt="" fill sizes="128px" className="object-cover" />
            </div>
            <div className="min-w-0 flex-1">
              <a href={`https://youtu.be/${v.id}`} target="_blank" rel="noopener noreferrer" className="font-medium text-espresso hover:underline">{v.title}</a>
              <p className="mt-1 text-xs text-roast">
                {v.kind === "short" ? "Short" : "Video"}, {v.category}, {formatDate(v.publishedAt)}{v.featured ? ", featured" : ""}
              </p>
            </div>
            <div className="flex gap-2">
              <form action={toggleVideoFeatured}>
                <input type="hidden" name="id" value={v.id} />
                <button className="btn btn-ghost !min-h-9 !px-3 text-xs">{v.featured ? "Unfeature" : "Feature"}</button>
              </form>
              <form action={removeVideoAction}>
                <input type="hidden" name="id" value={v.id} />
                <button className="btn !min-h-9 !px-3 text-xs text-[#7a2614] hover:bg-[#f7e1dc]">Remove</button>
              </form>
            </div>
          </li>
        ))}
      </ul>
    </>
  );
}
