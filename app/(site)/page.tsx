import Image from "next/image";
import Link from "next/link";
import { LeadStory, StoryCard, StoryRow } from "@/components/ArticleCard";
import { HeroDial } from "@/components/HeroDial";
import { SectionHead } from "@/components/PageIntro";
import { SocialLinks } from "@/components/Social";
import { VideoEmbed } from "@/components/VideoEmbed";
import { toCard } from "@/lib/content";
import { site, thumb } from "@/lib/site";
import { getAllArticles, getArticles, getVideos } from "@/lib/store";

export default async function HomePage() {
  const all = await getAllArticles();
  const cards = all.map(toCard);
  const featured = all.filter((a) => a.featured).map(toCard);
  const lead = featured[0] ?? cards[0];
  const sideFeatured = featured.filter((a) => a.id !== lead.id).slice(0, 3);
  const trending = all.filter((a) => a.trending).map(toCard).slice(0, 4);
  const knowledge = await getArticles("knowledge");
  const videos = await getVideos();
  const latestLong = videos.filter((v) => v.kind === "long").slice(0, 3);
  const latestShorts = videos.filter((v) => v.kind === "short").slice(0, 4);

  const topicCounts = new Map<string, number>();
  for (const a of all) for (const t of [a.category]) topicCounts.set(t, (topicCounts.get(t) ?? 0) + 1);
  const popularTopics = [
    "Latte Art", "Espresso", "Brewing", "Coffee Culture", "Home Brewing",
    "Coffee Origins & Beans", "Milk Steaming Techniques", "Coffee Roasting Science", "Arabica vs Robusta", "Espresso Extraction",
  ];

  return (
    <>
      {/* Hero */}
      <section className="wrap grid items-center gap-12 pb-20 pt-8 sm:pt-12 lg:grid-cols-12 lg:gap-8 lg:pb-28 lg:pt-16">
        <div className="lg:col-span-6">
          <h1 className="rise text-[2.65rem] leading-[1.02] sm:text-6xl lg:text-[4.6rem] xl:text-[5.2rem]">
            THE WORLD OF COFFEE, ONE CUP AT A TIME.
          </h1>
          <p className="rise mt-7 max-w-xl text-lg text-charcoal/80 sm:text-xl" style={{ animationDelay: "0.15s" }}>
            From coffee origins to espresso science, from barista fundamentals to beautiful latte art. Explore, learn, and master
            the art of coffee with Coffeezone71.
          </p>
          <div className="rise mt-9 flex flex-col gap-3 sm:flex-row" style={{ animationDelay: "0.3s" }}>
            <Link href="/knowledge" className="btn btn-primary">EXPLORE COFFEE</Link>
            <Link href="/academy" className="btn btn-ghost">START LEARNING</Link>
          </div>
          <p className="rise mt-10 text-sm text-roast" style={{ animationDelay: "0.45s" }}>
            {site.tagline}
          </p>
        </div>
        <div className="lg:col-span-6">
          <HeroDial src={thumb("34CKy8K8j8c")} alt="A rose poured in latte art by Sunil" />
        </div>
      </section>

      {/* Featured */}
      <section className="border-t border-line bg-white/50 py-20 lg:py-28" aria-labelledby="featured-h">
        <div className="wrap">
          <h2 id="featured-h" className="sr-only">Featured articles</h2>
          <LeadStory a={lead} />
          <div className="mt-16 grid gap-12 sm:grid-cols-2 lg:grid-cols-3 lg:gap-10">
            {sideFeatured.map((a) => <StoryCard key={a.id} a={a} />)}
          </div>
        </div>
      </section>

      {/* Topics + trending */}
      <section className="wrap grid gap-16 py-20 lg:grid-cols-12 lg:py-28">
        <div className="lg:col-span-5">
          <h2 className="text-4xl sm:text-5xl">Popular coffee topics</h2>
          <p className="mt-3 max-w-md text-charcoal/75">Jump straight to what you want to learn today.</p>
          <ul className="mt-8 flex flex-wrap gap-2.5">
            {popularTopics.map((t) => (
              <li key={t}>
                <Link
                  href={`/blog?topic=${encodeURIComponent(t)}`}
                  className="inline-flex min-h-11 items-center gap-2 rounded-full border border-espresso/20 bg-white px-4 text-[0.9375rem] text-espresso transition-colors hover:border-espresso hover:bg-espresso hover:text-cream"
                >
                  {t}
                  {topicCounts.get(t) ? <span className="text-xs opacity-60">{topicCounts.get(t)}</span> : null}
                </Link>
              </li>
            ))}
          </ul>
        </div>
        <div className="lg:col-span-6 lg:col-start-7">
          <h2 className="text-2xl">Trending this week</h2>
          <div className="mt-4">
            {trending.map((a, i) => <StoryRow key={a.id} a={a} index={i} />)}
          </div>
        </div>
      </section>

      {/* Knowledge highlights */}
      <section className="border-y border-line bg-[#efe6d8] py-20 lg:py-28">
        <div className="wrap">
          <SectionHead
            title="Coffee knowledge, from seed to cup"
            lede="Ten foundations every coffee lover should know, in the order we teach them."
            href="/knowledge"
            linkLabel="See all coffee knowledge"
          />
          <ol className="grid gap-x-12 md:grid-cols-2">
            {knowledge.map((k, i) => (
              <li key={k.id} className="border-t border-espresso/15">
                <Link href={`/knowledge/${k.slug}`} className="group flex items-baseline gap-5 py-5">
                  <span className="w-8 shrink-0 font-display text-xl text-roast">{String(i + 1).padStart(2, "0")}</span>
                  <span className="flex-1">
                    <span className="block font-display text-2xl text-espresso"><span className="link-underline">{k.category}</span></span>
                    <span className="mt-1 block text-[0.95rem] text-charcoal/70">{k.excerpt.split(".")[0]}.</span>
                  </span>
                </Link>
              </li>
            ))}
          </ol>
          <dl className="mt-16 grid grid-cols-2 gap-px overflow-hidden rounded-[3px] bg-espresso/15 sm:grid-cols-4">
            {[
              ["9 bar", "Pressure behind every espresso shot"],
              ["1:2", "Classic espresso brew ratio"],
              ["196 °C", "When first crack begins in the roaster"],
              ["55–65 °C", "The sweet spot for steamed milk"],
            ].map(([n, l]) => (
              <div key={n} className="bg-[#efe6d8] p-6">
                <dt className="font-display text-3xl text-espresso sm:text-4xl">{n}</dt>
                <dd className="mt-2 text-sm text-charcoal/75">{l}</dd>
              </div>
            ))}
          </dl>
        </div>
      </section>

      {/* Videos */}
      <section className="on-dark bg-charcoal py-20 text-cream lg:py-28" aria-labelledby="videos-h">
        <div className="wrap">
          <div className="mb-10 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <h2 id="videos-h" className="text-4xl text-cream sm:text-5xl">Latest from YouTube</h2>
              <p className="mt-3 text-cream/70">Tutorials, coffee science and life behind the bar. Watch right here.</p>
            </div>
            <div className="flex gap-3">
              <Link href="/videos" className="btn border border-cream/30 text-cream hover:bg-cream hover:text-espresso">All videos</Link>
              <a href={site.youtube.subscribe} target="_blank" rel="noopener noreferrer" className="btn btn-light">Subscribe</a>
            </div>
          </div>
          <div className="grid gap-8 lg:grid-cols-12">
            <div className="lg:col-span-8">
              <VideoEmbed id={latestLong[0].id} title={latestLong[0].title} sizes="(min-width: 1024px) 66vw, 100vw" />
              <h3 className="mt-4 text-2xl text-cream">{latestLong[0].title}</h3>
            </div>
            <div className="grid gap-6 sm:grid-cols-2 lg:col-span-4 lg:grid-cols-1">
              {latestLong.slice(1).map((v) => (
                <div key={v.id}>
                  <VideoEmbed id={v.id} title={v.title} sizes="(min-width: 1024px) 33vw, 50vw" />
                  <h3 className="mt-3 font-sans text-base font-medium leading-snug text-cream">{v.title}</h3>
                </div>
              ))}
            </div>
          </div>
          <h3 className="mt-16 font-sans text-sm font-semibold text-beige">Coffee Shorts</h3>
          <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
            {latestShorts.map((v) => (
              <div key={v.id}>
                <VideoEmbed id={v.id} title={v.title} vertical sizes="(min-width: 640px) 25vw, 50vw" />
                <p className="mt-2 line-clamp-2 text-sm text-cream/80">{v.title}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* About intro */}
      <section className="wrap grid items-center gap-12 py-20 lg:grid-cols-12 lg:py-28">
        <div className="lg:col-span-5">
          <div className="relative mx-auto aspect-[746/590] w-full max-w-md overflow-hidden rounded-t-full bg-black">
            <Image src={site.portrait} alt="Sunil, the barista behind Coffeezone71, holding a cold brew" fill sizes="(min-width: 1024px) 40vw, 90vw" className="object-cover" />
          </div>
        </div>
        <div className="lg:col-span-6 lg:col-start-7">
          <h2 className="text-4xl sm:text-5xl">Hi, I&apos;m Sunil. I teach coffee from behind the bar.</h2>
          <p className="mt-6 text-lg text-charcoal/80">
            I&apos;m a working barista in {site.location} and the person behind Coffeezone71. Every day I dial in espresso, steam
            milk and pour latte art for real guests. Here I share what I&apos;ve learned, in plain language, so you can make
            better coffee at home or start your own barista journey.
          </p>
          <div className="mt-8 flex flex-col gap-6 sm:flex-row sm:items-center">
            <Link href="/about" className="btn btn-primary">Read my story</Link>
            <SocialLinks className="text-espresso" />
          </div>
        </div>
      </section>
    </>
  );
}
