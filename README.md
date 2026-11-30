# Coffeezone71

The website for **Coffeezone71**: coffee knowledge, Barista Academy, beverage recipes, a blog and Sunil's YouTube library, with an admin dashboard for publishing.

Built with Next.js 15 (App Router), React 19, Tailwind CSS 4 and TypeScript.

## Run it locally

```bash
npm install
cp .env.example .env.local      # then edit the values
npm run dev                     # http://localhost:3000
```

In development the admin password defaults to `coffeezone71`. In production, sign-in stays off until you set `ADMIN_PASSWORD`.

## Publishing content (admin dashboard)

Go to **/admin** and sign in. From there you can:

- **Articles:** write in Markdown with a live preview. Choose a section (Blog, Coffee Knowledge, Barista Academy or Coffee Beverages), then publish or save as a draft. You can upload a cover image, attach a YouTube video and mark the article as featured or trending. Beverage articles also get a recipe card: ingredients, ratio, cup, time and facts.
- **Videos:** paste a YouTube or Shorts link to add it to the Video Library. Feature or remove videos.
- **Inbox & subscribers:** read contact-form messages, reply by email, and download newsletter subscribers as a CSV.

Changes go live immediately; there is no rebuild.

## Where content lives

Everything is plain JSON in `data/`:

| File | Contents |
|---|---|
| `data/articles.json` | All articles (blog, knowledge, academy, beverages) |
| `data/videos.json` | YouTube video library |
| `data/subscribers.json` | Newsletter sign-ups |
| `data/messages.json` | Contact-form messages |
| `data/uploads/` | Images uploaded in the admin |

`npm run seed -- --force` restores the original sample content and **overwrites** `articles.json` and `videos.json`.

To move to a database or a headless CMS (Sanity, Contentful, Supabase…) later, replace only `lib/store.ts`; the pages don't need to change.

## Deploy to Railway (step by step)

1. Push this project to a GitHub repository.
2. At https://railway.com, sign in with GitHub and choose **New Project → Deploy from GitHub repo**, then pick the repository. `railway.json` sets up the build automatically.
3. In the service, open **Settings → Volumes**, add a volume and set its mount path to `/data`.
4. Open **Variables** and add:
   - `DATA_DIR` = `/data`
   - `ADMIN_PASSWORD` = a strong password you'll remember
   - `SESSION_SECRET` = a long random string (40+ characters)
   - `NEXT_PUBLIC_SITE_URL` = your site address, for example `https://coffeezone71.com`
   - `NEXT_PUBLIC_GA_ID` = your Google Analytics ID (optional)
5. Under **Settings → Networking**, click **Generate Domain** for a free `*.up.railway.app` address, or add your own domain and follow Railway's DNS instructions.
6. Redeploy. On first start, the bundled content in `data/` is copied to the volume. After that, everything you publish in `/admin` is saved there.

## Deploying elsewhere

The admin saves files to disk, so the host needs a **persistent disk**:

- **Recommended:** a VPS (DigitalOcean, Hetzner, Lightsail) or Render/Railway/Fly.io with a mounted volume. Run `npm run build && npm start`, and set `DATA_DIR` to a folder on the volume, then copy `data/` into it.
- **Vercel / Netlify:** the public site works, but serverless file systems are read-only, so admin saves, contact messages and newsletter sign-ups won't persist. Use a database-backed `lib/store.ts` there.

Environment variables (see `.env.example`):

- `NEXT_PUBLIC_SITE_URL`: your domain; used in the sitemap, canonical URLs and share links.
- `ADMIN_PASSWORD` and `SESSION_SECRET`: admin sign-in. Use a long random secret.
- `NEXT_PUBLIC_GA_ID`: Google Analytics 4 measurement ID (optional).
- `DATA_DIR`, `UPLOAD_DIR`: optional storage locations.

## SEO

- Per-page titles, descriptions, canonical URLs, Open Graph and Twitter cards
- JSON-LD: `Article` for posts, `Recipe` for beverages, plus `VideoObject` when a video is attached
- `/sitemap.xml`, `/robots.txt` and an RSS feed at `/feed.xml`
- Optimized responsive images (AVIF/WebP) via `next/image`; YouTube players load only when clicked

## Brand

- Colours: Espresso `#3B2418`, Coffee Cream `#F5EFE6`, Warm Beige `#D8C3A5`, Dark Charcoal `#242424`, White
- Type: Bodoni Moda (headlines) and Hanken Grotesk (text)
- Logo: `components/Logo.tsx` (site), `public/logo.svg` and `app/icon.svg` (favicon)
- Site-wide settings (name, socials, YouTube channel): `lib/site.ts`
