import type { Metadata, Viewport } from "next";
import { Bodoni_Moda, Hanken_Grotesk } from "next/font/google";
import { Analytics } from "@/components/Analytics";
import { site } from "@/lib/site";
import "./globals.css";

const bodoni = Bodoni_Moda({
  subsets: ["latin"],
  variable: "--font-bodoni",
  display: "swap",
  axes: ["opsz"],
  style: ["normal", "italic"],
});
const hanken = Hanken_Grotesk({ subsets: ["latin"], variable: "--font-hanken", display: "swap" });

export const metadata: Metadata = {
  metadataBase: new URL(site.url),
  title: { default: `${site.name}: Coffee Knowledge & Barista Education`, template: `%s | ${site.name}` },
  description: site.description,
  applicationName: site.name,
  authors: [{ name: "Sunil", url: site.url }],
  keywords: ["coffee", "barista", "espresso", "latte art", "coffee education", "brewing", "specialty coffee", "Kuwait"],
  openGraph: {
    type: "website",
    siteName: site.name,
    title: `${site.name}: Explore Coffee. Master the Craft.`,
    description: site.description,
    url: site.url,
    images: [{ url: "https://i.ytimg.com/vi/34CKy8K8j8c/maxresdefault.jpg", width: 1280, height: 720, alt: "Latte art by Coffeezone71" }],
  },
  twitter: { card: "summary_large_image" },
  alternates: { canonical: "/", types: { "application/rss+xml": "/feed.xml" } },
};

export const viewport: Viewport = { themeColor: "#3B2418", width: "device-width", initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${bodoni.variable} ${hanken.variable}`}>
      <body>
        <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded focus:bg-espresso focus:px-4 focus:py-2 focus:text-cream">
          Skip to content
        </a>
        {children}
        <Analytics />
      </body>
    </html>
  );
}
