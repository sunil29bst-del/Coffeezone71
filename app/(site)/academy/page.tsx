import type { Metadata } from "next";
import Link from "next/link";
import { PageIntro } from "@/components/PageIntro";
import { readingTime } from "@/lib/content";
import { levels } from "@/lib/site";
import { getArticles } from "@/lib/store";

export const metadata: Metadata = {
  title: "Barista Academy",
  description: "A structured barista course from beginner to advanced: espresso, extraction, grinder calibration, dosing, milk steaming, latte art, recipes and pro tips.",
  alternates: { canonical: "/academy" },
};

const levelCopy: Record<string, string> = {
  Beginner: "Your first weeks behind the bar: tools, a consistent shot and great service.",
  Intermediate: "Dial in like a pro, texture silky milk and master the classic menu.",
  Advanced: "Latte art patterns and the habits of the best working baristas.",
};

export default async function AcademyPage() {
  const lessons = await getArticles("academy");
  let n = 0;

  return (
    <>
      <PageIntro
        title="Barista Academy"
        lede="A step-by-step course for home baristas and professionals. Eleven lessons across three levels, each with a video you can practise along with."
      >
        <nav aria-label="Levels" className="mt-8 flex flex-wrap gap-2.5">
          {levels.map((l) => (
            <a key={l} href={`#${l.toLowerCase()}`} className="inline-flex min-h-11 items-center rounded-full border border-espresso/25 bg-white px-5 font-medium text-espresso hover:border-espresso">
              {l}
              <span className="ml-2 text-sm text-roast">{lessons.filter((x) => x.level === l).length} lessons</span>
            </a>
          ))}
        </nav>
      </PageIntro>

      <div className="pb-24">
        {levels.map((level, li) => {
          const items = lessons.filter((x) => x.level === level);
          return (
            <section key={level} id={level.toLowerCase()} className="scroll-mt-24 border-t border-line py-14 lg:py-20" aria-labelledby={`lvl-${level}`}>
              <div className="wrap grid gap-10 lg:grid-cols-12">
                <div className="lg:col-span-4">
                  <p className="kicker">Level {li + 1} of 3</p>
                  <h2 id={`lvl-${level}`} className="mt-2 text-4xl sm:text-5xl">{level}</h2>
                  <p className="mt-4 max-w-sm text-charcoal/75">{levelCopy[level]}</p>
                  {/* Level progress bar: filled to this level */}
                  <div className="mt-6 flex max-w-[12rem] gap-1.5" aria-hidden="true">
                    {levels.map((_, i) => <span key={i} className={`h-1 flex-1 rounded-full ${i <= li ? "bg-espresso" : "bg-line"}`} />)}
                  </div>
                </div>
                <ol className="lg:col-span-8">
                  {items.map((lesson) => {
                    n += 1;
                    return (
                      <li key={lesson.id} className="border-b border-line last:border-b-0">
                        <Link href={`/academy/${lesson.slug}`} className="group grid grid-cols-[2.75rem_1fr] gap-4 py-6 sm:grid-cols-[3.5rem_1fr_auto] sm:items-center">
                          <span className="grid h-11 w-11 place-items-center rounded-full border border-espresso/25 font-display text-lg text-espresso transition-colors group-hover:bg-espresso group-hover:text-cream">
                            {n}
                          </span>
                          <span>
                            <span className="block font-display text-2xl leading-tight text-espresso"><span className="link-underline">{lesson.category}</span></span>
                            <span className="mt-1 block text-[0.95rem] text-charcoal/75">{lesson.excerpt}</span>
                          </span>
                          <span className="col-start-2 text-sm text-roast sm:col-start-auto sm:text-right">
                            {readingTime(lesson.body)} min read{lesson.videoId ? " + video" : ""}
                          </span>
                        </Link>
                      </li>
                    );
                  })}
                </ol>
              </div>
            </section>
          );
        })}
      </div>
    </>
  );
}
