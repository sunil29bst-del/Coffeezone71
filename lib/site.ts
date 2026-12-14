// Global brand settings. Edit these to change what appears site-wide.
export const site = {
  name: "Coffeezone71",
  tagline: "Explore Coffee. Master the Craft. Share the Passion.",
  description:
    "Coffee education from a working barista: origins, espresso science, brewing methods, latte art and barista training for coffee lovers and professionals.",
  url: process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000",
  ownerName: "Sunil",
  ownerHandle: "@barista.sunil",
  portrait: "/images/sunil-portrait.jpg",
  location: "Kuwait",
  email: "hello@coffeezone71.com",
  youtube: {
    handle: "@Coffeezone71",
    url: "https://www.youtube.com/@coffeezone71",
    subscribe: "https://www.youtube.com/@coffeezone71?sub_confirmation=1",
    channelId: "UCYHwEJ3sOSK1Gmsw11MTbmQ",
  },
  social: [
    { name: "YouTube", handle: "@Coffeezone71", url: "https://www.youtube.com/@coffeezone71" },
    { name: "Instagram", handle: "@barista.sunil", url: "https://www.instagram.com/barista.sunil" },
    { name: "TikTok", handle: "@barista.sunil", url: "https://www.tiktok.com/@barista.sunil" },
    { name: "Facebook", handle: "@barista.sunil", url: "https://www.facebook.com/barista.sunil" },
  ],
};

export const nav = [
  { href: "/knowledge", label: "Knowledge" },
  { href: "/academy", label: "Academy" },
  { href: "/beverages", label: "Beverages" },
  { href: "/blog", label: "Blog" },
  { href: "/videos", label: "Videos" },
  { href: "/about", label: "About" },
];

export const sections = {
  blog: { label: "Blog", base: "/blog" },
  knowledge: { label: "Coffee Knowledge", base: "/knowledge" },
  academy: { label: "Barista Academy", base: "/academy" },
  beverage: { label: "Coffee Beverages", base: "/beverages" },
} as const;

export const levels = ["Beginner", "Intermediate", "Advanced"] as const;

export const thumb = (videoId: string) => `https://i.ytimg.com/vi/${videoId}/maxresdefault.jpg`;
