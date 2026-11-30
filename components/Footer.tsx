import Link from "next/link";
import { nav, site } from "@/lib/site";
import { Logo } from "./Logo";
import { NewsletterForm } from "./NewsletterForm";
import { SocialLinks } from "./Social";

export function Footer() {
  return (
    <footer className="on-dark bg-espresso text-cream">
      <div className="wrap grid gap-14 py-16 lg:grid-cols-12 lg:py-24">
        <div className="lg:col-span-6">
          <h2 className="max-w-md text-4xl text-cream sm:text-5xl">One good coffee lesson, every week.</h2>
          <p className="mt-4 max-w-md text-cream/75">
            New articles, videos and barista tips in your inbox. No spam; unsubscribe whenever you like.
          </p>
          <NewsletterForm tone="dark" className="mt-8 max-w-md" />
        </div>
        <div className="grid grid-cols-2 gap-10 sm:grid-cols-3 lg:col-span-5 lg:col-start-8">
          <div>
            <p className="text-sm font-semibold text-beige">Explore</p>
            <ul className="mt-4 space-y-2.5">
              {nav.map((n) => (
                <li key={n.href}>
                  <Link href={n.href} className="text-cream/80 transition-colors hover:text-cream">
                    {n.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div>
            <p className="text-sm font-semibold text-beige">Work together</p>
            <ul className="mt-4 space-y-2.5">
              <li><Link href="/contact" className="text-cream/80 hover:text-cream">Contact</Link></li>
              <li><Link href="/contact?topic=Collaboration" className="text-cream/80 hover:text-cream">Collaborations</Link></li>
              <li><Link href="/contact?topic=Barista%20training" className="text-cream/80 hover:text-cream">Barista training</Link></li>
              <li><a href={site.youtube.subscribe} target="_blank" rel="noopener noreferrer" className="text-cream/80 hover:text-cream">Subscribe on YouTube</a></li>
            </ul>
          </div>
          <div className="col-span-2 sm:col-span-1">
            <p className="text-sm font-semibold text-beige">Follow</p>
            <SocialLinks className="mt-4" />
          </div>
        </div>
      </div>
      <div className="border-t border-cream/10">
        <div className="wrap flex flex-col gap-4 py-8 text-sm text-cream/60 sm:flex-row sm:items-center sm:justify-between">
          <Link href="/" aria-label="Coffeezone71 home"><Logo inverted /></Link>
          <p>{site.tagline}</p>
          <p>© {new Date().getFullYear()} Coffeezone71</p>
        </div>
      </div>
    </footer>
  );
}
