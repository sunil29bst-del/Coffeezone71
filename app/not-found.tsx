import Link from "next/link";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";

export default function NotFound() {
  return (
    <>
      <Header />
      <main id="main" className="wrap py-24 lg:py-36">
        <p className="font-display text-8xl text-beige">404</p>
        <h1 className="mt-4 text-5xl">This cup is empty.</h1>
        <p className="mt-4 max-w-md text-charcoal/80">The page you were looking for has moved or never existed. Try searching the blog or go back home.</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/" className="btn btn-primary">Go home</Link>
          <Link href="/blog#search" className="btn btn-ghost">Search articles</Link>
        </div>
      </main>
      <Footer />
    </>
  );
}
