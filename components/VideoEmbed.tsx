"use client";

import Image from "next/image";
import { useState } from "react";

// Click-to-load YouTube player: shows the thumbnail until played, so pages stay fast.
export function VideoEmbed({
  id,
  title,
  vertical = false,
  className = "",
  sizes = "(min-width: 1024px) 50vw, 100vw",
}: {
  id: string;
  title: string;
  vertical?: boolean;
  className?: string;
  sizes?: string;
}) {
  const [playing, setPlaying] = useState(false);
  const ratio = vertical ? "aspect-[9/16]" : "aspect-video";

  return (
    <div className={`relative overflow-hidden rounded-[3px] bg-charcoal ${ratio} ${className}`}>
      {playing ? (
        <iframe
          className="absolute inset-0 h-full w-full"
          src={`https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&modestbranding=1`}
          title={title}
          allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
          allowFullScreen
        />
      ) : (
        <button type="button" onClick={() => setPlaying(true)} className="group absolute inset-0 h-full w-full" aria-label={`Play video: ${title}`}>
          <Image
            src={`https://i.ytimg.com/vi/${id}/${vertical ? "oar2" : "maxresdefault"}.jpg`}
            alt=""
            fill
            sizes={sizes}
            className="object-cover opacity-90 transition-opacity duration-300 group-hover:opacity-100"
            onError={(e) => {
              const img = e.currentTarget;
              if (!img.dataset.fallback) {
                img.dataset.fallback = "1";
                img.srcset = "";
                img.src = `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;
              }
            }}
          />
          <span className="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent" />
          <span className="absolute left-1/2 top-1/2 grid h-16 w-16 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full bg-cream/95 text-espresso shadow-lg transition-transform duration-300 group-hover:scale-110">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M8 5.5v13l10.5-6.5L8 5.5Z" />
            </svg>
          </span>
        </button>
      )}
    </div>
  );
}
