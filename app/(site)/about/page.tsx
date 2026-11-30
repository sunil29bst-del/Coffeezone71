import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { SocialIcon } from "@/components/Social";
import { site } from "@/lib/site";

export const metadata: Metadata = {
  title: "About Sunil",
  description: "Meet Sunil, the working barista behind Coffeezone71, sharing coffee education, espresso, brewing and latte art from Kuwait.",
  alternates: { canonical: "/about" },
};

const journey = [
  {
    title: "The first cup that mattered",
    text: "Like most people, I started with coffee as a habit. The day I tasted a well-made espresso, sweet and thick and nothing like what I was used to, it became a question: why does this taste so different?",
  },
  {
    title: "Behind the bar",
    text: "That question took me behind the bar. As a barista in Kuwait I've pulled thousands of shots, steamed endless pitchers of milk and learned the craft the honest way: through busy mornings, patient trainers and many imperfect hearts.",
  },
  {
    title: "Learning never stops",
    text: "Seminars, cupping sessions, latte art throwdowns with colleagues and lots of reading. Every new coffee teaches something about origin, roast or technique, and I keep notes on all of it.",
  },
  {
    title: "Teaching what I learn",
    text: "Training new baristas showed me I love teaching as much as brewing. Coffeezone71 is that classroom, opened up to everyone: my channel, this website and the community around them.",
  },
];

export default function AboutPage() {
  return (
    <>
      <section className="wrap grid items-end gap-12 pb-16 pt-10 sm:pt-14 lg:grid-cols-12 lg:pb-24 lg:pt-20">
        <div className="lg:col-span-6">
          <h1 className="text-[2.75rem] sm:text-6xl lg:text-7xl">Hi, I&apos;m Sunil.</h1>
          <p className="mt-6 max-w-xl text-xl text-charcoal/85">
            I&apos;m a barista, a coffee enthusiast and the founder of Coffeezone71. I believe great coffee isn&apos;t a secret. It
            can be learned by anyone with a little curiosity and a good teacher.
          </p>
          <ul className="mt-8 space-y-3">
            {site.social.map((s) => (
              <li key={s.name}>
                <a href={s.url} target="_blank" rel="noopener noreferrer" className="group inline-flex items-center gap-3 text-espresso">
                  <span className="grid h-11 w-11 place-items-center rounded-full bg-espresso text-cream"><SocialIcon name={s.name} size={18} /></span>
                  <span>
                    <span className="block text-sm text-roast">{s.name}</span>
                    <span className="link-underline font-semibold">{s.handle}</span>
                  </span>
                </a>
              </li>
            ))}
          </ul>
        </div>
        <div className="lg:col-span-6">
          <div className="relative mx-auto aspect-[746/590] w-full max-w-xl overflow-hidden rounded-t-full bg-black">
            <Image src={site.portrait} alt="Sunil in his barista apron, holding a cold brew with cold foam" fill priority sizes="(min-width: 1024px) 50vw, 100vw" className="object-cover" />
          </div>
        </div>
      </section>

      <section className="border-y border-line bg-white/50 py-20 lg:py-28" aria-labelledby="journey-h">
        <div className="wrap grid gap-12 lg:grid-cols-12">
          <div className="lg:col-span-4">
            <h2 id="journey-h" className="text-4xl sm:text-5xl">My coffee journey</h2>
            <p className="mt-4 text-charcoal/75">From a curious coffee drinker to a barista who teaches.</p>
          </div>
          <ol className="relative lg:col-span-7 lg:col-start-6">
            {journey.map((j, i) => (
              <li key={j.title} className="relative grid grid-cols-[2.5rem_1fr] gap-5 pb-12 last:pb-0">
                {i < journey.length - 1 && <span className="absolute bottom-0 left-5 top-11 w-px bg-beige" aria-hidden="true" />}
                <span className="relative grid h-10 w-10 place-items-center rounded-full border border-espresso bg-cream font-display text-lg text-espresso">{i + 1}</span>
                <div>
                  <h3 className="text-2xl sm:text-3xl">{j.title}</h3>
                  <p className="mt-3 text-charcoal/80">{j.text}</p>
                </div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section className="wrap grid gap-14 py-20 lg:grid-cols-3 lg:py-28">
        <div>
          <h2 className="text-3xl">My barista experience</h2>
          <p className="mt-4 text-charcoal/80">
            I work behind a busy specialty bar every day: dialling in espresso each morning, building drinks at speed, pouring latte
            art and training new team members. Everything I teach has been tested on real guests.
          </p>
        </div>
        <div>
          <h2 className="text-3xl">Why I teach</h2>
          <p className="mt-4 text-charcoal/80">
            When someone pours their first heart, or finally understands why their espresso was sour, their face lights up. That
            moment is why I make videos and write here: to make coffee knowledge simple, practical and open to everyone.
          </p>
        </div>
        <div>
          <h2 className="text-3xl">My mission</h2>
          <p className="mt-4 text-charcoal/80">
            To educate, inspire and connect coffee lovers, aspiring baristas, professional baristas and coffee enthusiasts around
            the world through high-quality coffee content.
          </p>
        </div>
      </section>

      <section className="on-dark bg-espresso py-20 text-cream">
        <div className="wrap flex flex-col items-start gap-8 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-4xl text-cream sm:text-5xl">Let&apos;s brew something together.</h2>
            <p className="mt-3 max-w-xl text-cream/75">Training, brand collaborations, events or just a coffee question. I read every message.</p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link href="/contact" className="btn btn-light">Contact me</Link>
            <a href={site.youtube.subscribe} target="_blank" rel="noopener noreferrer" className="btn border border-cream/30 text-cream hover:bg-cream hover:text-espresso">Subscribe on YouTube</a>
          </div>
        </div>
      </section>
    </>
  );
}
