"use client";

import { useState } from "react";
import type { Video } from "@/lib/types";
import { VideoEmbed } from "./VideoEmbed";

const filters = ["All", "Education", "Barista Tutorials", "Latte Art", "Coffee Culture", "Vlog"] as const;

export function VideoLibrary({ videos }: { videos: Video[] }) {
  const [f, setF] = useState<(typeof filters)[number]>("All");
  const shown = videos.filter((v) => f === "All" || v.category === f);
  const long = shown.filter((v) => v.kind === "long");
  const shorts = shown.filter((v) => v.kind === "short");

  return (
    <div>
      <div role="group" aria-label="Filter videos" className="-mx-4 flex gap-2 overflow-x-auto px-4 pb-2 sm:mx-0 sm:flex-wrap sm:px-0">
        {filters.map((x) => (
          <button
            key={x}
            type="button"
            aria-pressed={f === x}
            onClick={() => setF(x)}
            className={`inline-flex min-h-10 shrink-0 items-center rounded-full border px-4 text-sm font-medium transition-colors ${
              f === x ? "border-cream bg-cream text-espresso" : "border-cream/25 text-cream hover:border-cream"
            }`}
          >
            {x}
          </button>
        ))}
      </div>

      {long.length > 0 && (
        <section className="mt-12" aria-labelledby="long-h">
          <h2 id="long-h" className="text-3xl text-cream">Lessons and stories</h2>
          <ul className="mt-8 grid gap-x-8 gap-y-12 sm:grid-cols-2 lg:grid-cols-3">
            {long.map((v) => (
              <li key={v.id}>
                <VideoEmbed id={v.id} title={v.title} sizes="(min-width: 1024px) 33vw, (min-width: 640px) 50vw, 100vw" />
                <p className="mt-3 flex gap-3 text-sm text-beige"><span>{v.category}</span>{v.duration && <span>{v.duration}</span>}</p>
                <h3 className="mt-1 font-sans text-lg font-medium leading-snug text-cream">{v.title}</h3>
              </li>
            ))}
          </ul>
        </section>
      )}

      {shorts.length > 0 && (
        <section className="mt-20" aria-labelledby="shorts-h">
          <h2 id="shorts-h" className="text-3xl text-cream">Coffee Shorts</h2>
          <p className="mt-2 text-cream/70">One-minute fixes and latte art practice.</p>
          <ul className="mt-8 grid grid-cols-2 gap-x-4 gap-y-8 sm:grid-cols-3 lg:grid-cols-5">
            {shorts.map((v) => (
              <li key={v.id}>
                <VideoEmbed id={v.id} title={v.title} vertical sizes="(min-width: 1024px) 20vw, (min-width: 640px) 33vw, 50vw" />
                <h3 className="mt-2 line-clamp-2 font-sans text-sm font-medium leading-snug text-cream/90">{v.title}</h3>
              </li>
            ))}
          </ul>
        </section>
      )}

      {shown.length === 0 && <p className="mt-12 text-cream/70">No videos in this category yet. Choose another category.</p>}
    </div>
  );
}
