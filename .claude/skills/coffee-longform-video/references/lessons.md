# Lessons from the Day 1 production (Dec 2026)

1. **Sunil films on an automatic café machine** (Starbucks). No portafilter, tamper, grinder dial or scale appears in his footage. The first script said "My basket is made for 18 grams… I weigh it" and "Let me show you…" — both had to be regenerated in general wording ("Most double baskets…", "Here's what a typical dial-in looks like…") and the stock-covered dial-in labelled "EXAMPLE DIAL-IN". Ask about the machine before writing.
2. **Uploads mix his footage with downloaded media.** One clip was another café's promo reel (logo + address) — excluded. He confirmed the other downloaded photos/clips were free-licensed; still ask every time.
3. **Ask, don't guess, about visual claims** — e.g. which of two cups is the under-extracted one. He confirmed the dark bubbly cup was the fast/sour shot.
4. **vidIQ `vidiq_compose` caps output at 240 s** — long-form must be edited locally with ffmpeg (this skill's `edit_video.py`).
5. **Network:** `assets.vidiq.com` (voice-over), `videos.pexels.com` (stock MP4s) must be allowed; the session used a personal "Coffeezone71" environment allowing both. vidIQ music downloads come from an amazonaws.com host (allowed by default).
6. **AI voice pace is faster than planned:** ~1,000 words came out at 5:00, not 7:00. With pauses and the end screen the video was 5:33. If a longer video is wanted, write more content rather than padding.
7. **ffprobe the first video stream** (`-select_streams v:0`) — phone clips sometimes list audio first.
8. **Thumbnail:** the first version let Sunil's photo cover the "good" cup; the fix was a narrower person panel and the cups scaled into a 1540 px sharp panel over a blurred fill. His grimace while tasting a sour shot makes a strong reaction face.
9. **Credits used for Day 1:** voice-over 70, line fixes 14, B-roll 6, music 25, keyword research 25. Report spend each time.
10. **Descriptions:** use real video IDs from `data/videos.json` for watch-next links; a placeholder ID slipped in once and had to be replaced.
