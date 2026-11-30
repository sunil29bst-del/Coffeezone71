import type { Metadata } from "next";
import { VideoEmbed } from "@/components/VideoEmbed";
import { VideoLibrary } from "@/components/VideoLibrary";
import { site } from "@/lib/site";
import { getVideos } from "@/lib/store";

export const metadata: Metadata = {
  title: "Video Library",
  description: "Coffee education videos, barista tutorials, latte art and Coffee Shorts from the Coffeezone71 YouTube channel.",
  alternates: { canonical: "/videos" },
};

const playlists = [
  { title: "Latte Art from zero", desc: "Heart, tulip, rosetta, swan: practise in this order.", category: "Latte Art" },
  { title: "Fix your espresso", desc: "Sour, bitter, no crema? One-minute diagnoses.", category: "Barista Tutorials" },
  { title: "Coffee science", desc: "Origins, processing and roasting, explained simply.", category: "Education" },
];

export default async function VideosPage() {
  const videos = await getVideos();
  const hero = videos.find((v) => v.featured && v.kind === "long") ?? videos[0];

  return (
    <div className="on-dark bg-charcoal text-cream">
      <section className="wrap grid gap-10 pb-16 pt-12 lg:grid-cols-12 lg:pb-20 lg:pt-20">
        <div className="lg:col-span-5">
          <h1 className="text-[2.75rem] text-cream sm:text-6xl">Video Library</h1>
          <p className="mt-6 max-w-md text-lg text-cream/75">
            Every Coffeezone71 video in one place. Press play to watch right here, no need to leave the page.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href={site.youtube.subscribe} target="_blank" rel="noopener noreferrer" className="btn btn-light">Subscribe to {site.youtube.handle}</a>
            <a href={site.youtube.url} target="_blank" rel="noopener noreferrer" className="btn border border-cream/30 text-cream hover:bg-cream hover:text-espresso">Open on YouTube</a>
          </div>
        </div>
        <div className="lg:col-span-7">
          <VideoEmbed id={hero.id} title={hero.title} sizes="(min-width: 1024px) 58vw, 100vw" />
          <p className="mt-4 text-lg text-cream">{hero.title}</p>
        </div>
      </section>

      <section className="border-y border-cream/10 bg-espresso-deep py-12" aria-labelledby="pl-h">
        <div className="wrap">
          <h2 id="pl-h" className="text-3xl text-cream">Featured playlists</h2>
          <ul className="mt-6 grid gap-4 md:grid-cols-3">
            {playlists.map((p) => {
              const count = videos.filter((v) => v.category === p.category).length;
              return (
                <li key={p.title} className="rounded-[4px] border border-cream/10 p-6">
                  <p className="font-display text-2xl text-cream">{p.title}</p>
                  <p className="mt-2 text-sm text-cream/70">{p.desc}</p>
                  <p className="mt-4 text-sm font-semibold text-beige">{count} videos</p>
                </li>
              );
            })}
          </ul>
        </div>
      </section>

      <section className="wrap py-16 lg:py-24">
        <VideoLibrary videos={videos} />
      </section>
    </div>
  );
}
