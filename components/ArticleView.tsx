import Link from "next/link";
import { articleUrl, formatDate, readingTime, renderMarkdown, toCard } from "@/lib/content";
import { sections, site } from "@/lib/site";
import type { Article } from "@/lib/types";
import { StoryCard } from "./ArticleCard";
import { Cover } from "./Cover";
import { ShareButtons } from "./ShareButtons";
import { VideoEmbed } from "./VideoEmbed";

export function ArticleView({
  article: a,
  related,
  prev,
  next,
}: {
  article: Article;
  related: Article[];
  prev?: Article;
  next?: Article;
}) {
  const sec = sections[a.section];
  const url = `${site.url}${articleUrl(a)}`;
  const minutes = readingTime(a.body);
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": a.beverage ? "Recipe" : "Article",
    headline: a.title,
    name: a.title,
    description: a.excerpt,
    image: [a.cover],
    datePublished: a.publishedAt,
    dateModified: a.updatedAt,
    author: { "@type": "Person", name: "Sunil", url: `${site.url}/about` },
    publisher: { "@type": "Organization", name: site.name, url: site.url },
    mainEntityOfPage: url,
    keywords: a.tags.join(", "),
    ...(a.beverage && {
      recipeCategory: "Coffee",
      recipeIngredient: a.beverage.ingredients,
    }),
    ...(a.videoId && {
      video: {
        "@type": "VideoObject",
        name: a.title,
        description: a.excerpt,
        thumbnailUrl: `https://i.ytimg.com/vi/${a.videoId}/maxresdefault.jpg`,
        embedUrl: `https://www.youtube.com/embed/${a.videoId}`,
        uploadDate: a.publishedAt,
      },
    }),
  };

  return (
    <article>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <header className="wrap pt-8 sm:pt-12 lg:pt-16">
        <nav aria-label="Breadcrumb" className="text-sm text-roast">
          <ol className="flex flex-wrap gap-2">
            <li><Link href="/" className="hover:text-espresso">Home</Link></li>
            <li aria-hidden="true">/</li>
            <li><Link href={sec.base} className="hover:text-espresso">{sec.label}</Link></li>
          </ol>
        </nav>
        <div className="mt-6 max-w-4xl">
          <p className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-roast">
            <span className="font-semibold text-espresso">{a.category}</span>
            {a.level && <span>{a.level} level</span>}
            <span>{minutes} min read</span>
          </p>
          <h1 className="mt-4 text-[2.5rem] sm:text-6xl lg:text-[4.25rem]">{a.title}</h1>
          <p className="mt-6 max-w-2xl text-lg text-charcoal/80 sm:text-xl">{a.excerpt}</p>
          <p className="mt-6 text-sm text-roast">
            By <Link href="/about" className="font-semibold text-espresso hover:underline">Sunil</Link>, published{" "}
            <time dateTime={a.publishedAt}>{formatDate(a.publishedAt)}</time>
          </p>
        </div>
      </header>

      <div className="wrap mt-10 lg:mt-14">
        <Cover src={a.cover} alt={a.coverAlt || a.title} sizes="(min-width: 1248px) 1168px, 100vw" priority className="aspect-[16/9] rounded-[3px] lg:aspect-[21/9]" />
      </div>

      <div className="wrap grid gap-12 py-12 lg:grid-cols-12 lg:py-16">
        <div className="lg:col-span-8">
          {a.beverage && (
            <section aria-label="Recipe card" className="mb-12 rounded-[4px] border border-line bg-white p-6 sm:p-8">
              <h2 className="text-3xl">Recipe</h2>
              <dl className="mt-6 grid gap-5 sm:grid-cols-3">
                {a.beverage.ratio && <div><dt className="kicker">Ratio</dt><dd className="mt-1 text-espresso">{a.beverage.ratio}</dd></div>}
                {a.beverage.cup && <div><dt className="kicker">Cup</dt><dd className="mt-1 text-espresso">{a.beverage.cup}</dd></div>}
                {a.beverage.time && <div><dt className="kicker">Time</dt><dd className="mt-1 text-espresso">{a.beverage.time}</dd></div>}
              </dl>
              <h3 className="mt-8 font-sans text-base font-semibold text-espresso">Ingredients</h3>
              <ul className="mt-3 space-y-2">
                {a.beverage.ingredients.map((i) => (
                  <li key={i} className="flex gap-3"><span className="mt-2.5 h-1.5 w-1.5 shrink-0 rounded-full bg-beige" aria-hidden="true" />{i}</li>
                ))}
              </ul>
            </section>
          )}

          <div className="prose-coffee" dangerouslySetInnerHTML={{ __html: renderMarkdown(a.body) }} />

          {a.beverage?.facts.length ? (
            <section className="mt-12 max-w-2xl border-l-2 border-beige pl-6">
              <h2 className="text-3xl">Interesting facts</h2>
              <ul className="mt-4 space-y-3 text-charcoal/85">
                {a.beverage.facts.map((f) => <li key={f}>{f}</li>)}
              </ul>
            </section>
          ) : null}

          {a.videoId && (
            <section className="mt-14 max-w-2xl" aria-labelledby="watch-h">
              <h2 id="watch-h" className="text-3xl">Watch the video</h2>
              <VideoEmbed id={a.videoId} title={a.title} className="mt-5" sizes="(min-width: 1024px) 42rem, 100vw" />
            </section>
          )}

          <div className="mt-12 max-w-2xl border-t border-line pt-8">
            <ShareButtons url={url} title={a.title} />
            {a.tags.length > 0 && (
              <ul className="mt-6 flex flex-wrap gap-2" aria-label="Tags">
                {a.tags.map((t) => (
                  <li key={t}>
                    <Link href={`/blog?q=${encodeURIComponent(t)}`} className="inline-flex min-h-9 items-center rounded-full bg-[#efe6d8] px-3.5 text-sm text-espresso hover:bg-beige">
                      {t}
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {(prev || next) && (
            <nav aria-label="Lesson navigation" className="mt-12 grid max-w-2xl gap-4 sm:grid-cols-2">
              {prev ? (
                <Link href={articleUrl(prev)} className="rounded-[4px] border border-line bg-white p-5 hover:border-espresso">
                  <span className="text-sm text-roast">Previous</span>
                  <span className="mt-1 block font-display text-xl text-espresso">{prev.category}</span>
                </Link>
              ) : <span />}
              {next && (
                <Link href={articleUrl(next)} className="rounded-[4px] border border-line bg-white p-5 text-right hover:border-espresso">
                  <span className="text-sm text-roast">Next</span>
                  <span className="mt-1 block font-display text-xl text-espresso">{next.category}</span>
                </Link>
              )}
            </nav>
          )}
        </div>

        <aside className="lg:col-span-4">
          <div className="sticky top-28 rounded-[4px] bg-espresso p-7 text-cream on-dark">
            <p className="font-display text-2xl text-cream">Learn with Sunil on YouTube</p>
            <p className="mt-3 text-sm text-cream/75">Short, practical coffee lessons from behind a real bar. New videos every week.</p>
            <a href={site.youtube.subscribe} target="_blank" rel="noopener noreferrer" className="btn btn-light mt-6 w-full">
              Subscribe to {site.youtube.handle}
            </a>
          </div>
        </aside>
      </div>

      {related.length > 0 && (
        <section className="border-t border-line bg-white/50 py-16 lg:py-20" aria-labelledby="related-h">
          <div className="wrap">
            <h2 id="related-h" className="text-3xl sm:text-4xl">Keep reading</h2>
            <div className="mt-10 grid gap-12 sm:grid-cols-2 lg:grid-cols-3 lg:gap-10">
              {related.map((r) => <StoryCard key={r.id} a={toCard(r)} />)}
            </div>
          </div>
        </section>
      )}
    </article>
  );
}
