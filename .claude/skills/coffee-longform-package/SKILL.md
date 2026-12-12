---
name: coffee-longform-package
description: Plan and write a complete long-form YouTube video package for the Coffee Zone channel (@coffeezone71, Barista Sunil) — 10 SEO titles with a pick, a 16:9 thumbnail concept + AI image prompt, a recording script with hook/intro/body/engaging end and scene codes (V01, G01…), a shot list of materials to film, SEO description with chapters, copy-ready tags, hashtags, pinned comment, community post, Instagram/Facebook captions, end-screen and playlist picks. Use this whenever the user gives a coffee, espresso, barista, latte art, coffee history, beans, Starbucks/café culture or coffee-industry topic for a YouTube video, says "Video N" or "Day N" from the content calendar, or asks for a script, titles, description or "complete package" for a Coffee Zone long video — even if they only name the topic. For 60-second Shorts use coffee-shorts-script instead; to turn a finished script into an edited video use coffee-longform-video.
---

# Coffee Zone · long-form video package

The goal is a package Sunil can film and publish from without asking follow-up questions, and that a viewer can trust: accurate coffee facts, no clickbait, and nothing on screen or in the voice that claims more than the footage shows.

Read `references/channel.md` first — it has the brand, audience, existing videos to link (and not repeat), the calendar and keyword data, and the accuracy rules.

## Workflow

1. **Pin the topic.** If the user says "Video N" (upload order; "Day 1" = Video 1), take topic, title idea, thumbnail text, hook and keywords from `youtube-strategy/02-30-day-content-calendar.md` in the Coffeezone71 repo. Check `data/videos.json` so the video goes deeper than anything already published and links back to it.
2. **Ask what footage is realistic before writing the body** (one short question is enough if you don't know): which machine Sunil will film on. He works on an automatic café machine (no portafilter, tamper, grinder dial or scale in shot). A script that says "let me show you" or "I weigh it every time" over stock footage misleads viewers and had to be re-recorded once. Either write steps that his footage can show, or phrase stock-covered steps in the general voice ("Most double baskets…", "Here's what a typical dial-in looks like…").
3. **Write the package** in the structure below and save it as `youtube-strategy/NN-dayX-<slug>-package.md` (next free NN). Keep the recording script also as a clean voice-only block — that text goes straight into the AI voice-over.
4. **Commit and push** to the session's working branch, send the file with SendUserFile, and give a short summary in chat (title pick, hook, what to film).

## Package structure

```
# Video Package · Day X · <Topic>
Publish: <date, 16:00 Kuwait> · Series: <Barista Academy Ep. N / Coffee Knowledge / Coffee Culture> · Target: 5–8 min

## A. Titles — 10 options, then "Best title" + 3–4 reasons + one A/B backup
## B. Thumbnail (16:9, 3840×2160) — main concept, exact text (2–5 words), subject/background,
      colour & lighting, composition, AI image prompt (no text/logos/faces generated), alternative concept
## C. Recording script — sections HOOK (0–15 s) · INTRO · BODY (steps) · ENGAGING END
      each line: `V01` *what's on screen* > spoken line. Graphics are `G01…` (the editor draws them).
      Put real-world numbers in [brackets] so Sunil can replace them with what he actually pulls.
## C2. Voice-over only — the spoken lines in order, one paragraph per scene code (≈ 900–1,100 words)
## C3. Materials to film — table: code · shot · notes; photos; voice/recording tips; info needed
## D. SEO description — first 2 lines with the main keyword, learn-list, CHAPTERS placeholder
      (final chapters come from the edit), challenge, watch-next links, subscribe, socials,
      notes (recipes are starting points; not sponsored/affiliated; AI voice if used), #3 hashtags
## E. Tags — comma-separated, ≤ 500 characters total (count them)
## F. Hashtags — 3–5
## G. Pinned comment · Community post (+ poll) · Facebook · Instagram (@barista.sunil) ·
      End-screen picks (next episode first) · Playlist · Cards. The channel is long-form only, 2 videos a week
      (Mon & Thu 16:00 GMT+3): no Shorts or promo clips unless Sunil asks.
```

## Script craft (why it works)

- **Hook in 5–15 s:** show a contrast or result on screen, then promise the fix ("Same beans, same machine… one small adjustment"). No greeting before the hook.
- **Open loop:** promise one thing at the end (e.g. "the #1 beginner mistake") and pay it off — it lifts retention, but only promise what the video delivers.
- **Intro line every time:** "I'm Sunil, a professional barista, and this is Coffee Zone." plus the series/episode name.
- **Teach with an analogy first** (tea steeping for extraction), then the numbers.
- **One idea per scene code**, 1–3 sentences, so every line gets its own shot.
- **Engaging end:** pay off the loop → a concrete challenge that produces comments ("comment dose, yield, time") → tease the next calendar video by its release day (Monday/Thursday) → subscribe line → "See you behind the bar."
- **Natural, simple English**; define every term the first time it appears.

## Accuracy rules

- State ranges as starting points (e.g. 18 g in / ~36 g out / ~25–32 s), not laws.
- Legends are legends (Kaldi). Prices, production shares, caffeine %: only with a named, dated source shown on screen — otherwise leave them out and flag "verify before recording".
- Starbucks/brands: educational use only, no logo as the main thumbnail graphic, add "not sponsored or affiliated" to the description.
- If a fact can't be checked, say so in the package rather than inventing it.
