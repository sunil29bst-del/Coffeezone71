---
name: coffee-longform-video
description: Produce and publish a Coffee Zone long-form YouTube video (16:9, 4–8 min) from a finished script — AI voice-over (vidIQ, "Chris" voice), review of Sunil's uploaded clips/photos, free Pexels stock B-roll for missing shots, ffmpeg edit with on-screen text, animated graphics, music and end screen, a thumbnail built from his own footage, timed English subtitles (SRT), chapters, and a complete YouTube Studio upload guide (title, description, tags, settings, end screen, cards, schedule, pinned comment, social posts). Use this whenever the user wants a Coffee Zone/@barista.sunil video edited, a voice-over generated, uploaded footage turned into a video, a thumbnail made, or "everything needed to post on YouTube" — even if they just upload clips and say "edit this" or "make the video". Write the script first with coffee-longform-package; for vertical Shorts use coffee-shorts-video.
---

# Coffee Zone · long-form production

Turns a script (from `coffee-longform-package`) plus Sunil's footage into a finished, honest, upload-ready video. The Day 1 video (*How to Dial In Espresso*) was made exactly this way — `references/day1-project.json` (and `references/video2-project.json`, a drinks explainer mixing his clips, photos and Pexels stock) are full worked examples and `references/lessons.md` lists what went wrong the first time. Read lessons.md before starting.

Tools: Bash (ffmpeg, ffprobe, Python + Pillow, Inter fonts at `/usr/share/fonts/opentype/inter/`), vidIQ MCP tools (voice-over, B-roll search, music), SendUserFile. Work in `production/dayN/` inside the Coffeezone71 repo — that folder is git-ignored (large media); commit only text deliverables to `youtube-strategy/`.

## 1 · Voice-over
- Check the vidIQ balance first (`vidiq_balance`) and say what the step will cost (≈ 28 credits per 1,000 characters; a 6-min script ≈ 70–170).
- Ask which voice once if not known; Sunil chose **Chris — `iP95p4xoKVk53GoZ742B`** (natural, down-to-earth American male). If he later wants his own voice, offer a clone from 1–2 min of clean recording.
- Call `vidiq_voiceover_generate` with **`scriptLines` — one entry per scene code**, in order. One file per line is what makes the edit line up shot-by-shot and lets you re-record a single line cheaply later.
- Keep brackets out of the text (vidIQ reads `[ ]` as acting tags). Spell numbers as they should be spoken ("one to two", "18 grams").
- Download every line to `voiceover/lines/NN_CODE.mp3` (e.g. `14_V12.mp3`) and the full file. `assets.vidiq.com` must be on the network allowlist.
- Write a cue sheet (scene → start → length) so Sunil knows how long each clip must be (film ≥ 3 s longer).
- Remind him: tick **Altered or synthetic content** on upload, because the AI voice says "I'm Sunil".

## 2 · Footage review (before cutting anything)
For each upload: `ffprobe` (size, fps, duration, audio) and a contact sheet (`fps=6/dur,scale…,tile=6x1`), then per-second grids for talking/tasting clips to find exact moments (sip, reaction, smile, walk-in). Then check, and ask in **one** AskUserQuestion round if anything is unclear:
- **Does the footage match what the voice claims?** If the voice says "let me show you / I weigh it" but there's no such shot, either regenerate those lines in general wording or ask him to film them.
- **Rights:** clips/photos that look downloaded (watermarks, other cafés' logos, Pinterest-style shots) — ask if they're his or free-licensed; leave out anything branded by another business.
- **Accuracy of visual claims** (e.g. which cup is the sour shot) — ask rather than guess.
- **Brand logos** visible (he films at a Starbucks): he chose to keep them; add the non-affiliation line to the description.

## 3 · Stock B-roll for missing shots
`vidiq_find_broll` (1 credit/search, landscape) with specific queries ("barista tamping espresso portafilter", "weighing coffee on digital scale espresso", "empty coffee shop morning", "bottomless portafilter espresso extraction slow motion"). Download the MP4s into `stock/` (needs `videos.pexels.com` on the allowlist — if refused, propose an environment change rather than looking for other hosts). Keep `stock/list.txt` as `id|mp4|photographer|page` for credits. Make contact sheets and pick shots that match each line.

## 4 · Music
`vidiq_generate_music` (25 credits, instrumental, 180 s, e.g. "warm lo-fi acoustic café, nylon guitar, Rhodes, brushed drums, 85 BPM, unobtrusive under speech"). Save as `music.mp3`; the editor loops it, ducks it under the voice and fades it out.

## 5 · Edit
Write `project.json` (schema at the top of `scripts/edit_video.py`; copy the structure of `references/day1-project.json`):
- one **segment per voice line**; clip lengths are relative and get scaled to fill the line + pause;
- change picture every ~3–6 s; Sunil's real footage for anything presented as his, stock for generic technique;
- comparisons: `{"split": [[srcA, start, "LABEL"], [srcB, start, "LABEL"]]}` puts two shots side by side; animated cup diagrams come from `scripts/cup_anims.py <out_dir>` (milk-steaming diagrams: `scripts/milk_anims.py`; latte-art pours, top-down hearts and mistake cards: `scripts/latte_anims.py`; bean shapes, species cards, country maps (Natural Earth GeoJSON), flavour chips and recap tables: `scripts/species_anims.py`; maps with travel routes, stamps and timelines for history videos: `scripts/history_anims.py`; bar workflows, timelines of overlapping steps, order tickets and station layouts: `scripts/workflow_anims.py`; interview/Q&A quote cards, ✓/✗ tip lists and wrong-vs-right cards, in 16:9 or `--vertical`: `scripts/interview_anims.py`;  customer service models (SOLAS letter tiles, HEART blocks, customer/barista figures, speech bubbles): `scripts/customer_anims.py`; espresso taste/extraction (dial, flavour timeline, grind particles, channeling): `scripts/extraction_anims.py`; black coffee drinks (glasses filling with water/espresso, step cards, mistake cards, photo hooks): `scripts/blackcoffee_anims.py`; comment-driven Q&A / fact-checks (real post screenshot, viewer quote cards, score bars, cupping sheets, stamps): `scripts/specialty_anims.py`; careers / job explainers (career staircase, side-door cards, numbered job tiles, step headers, lock/key/café icons, word-timed with at(line, word)): `scripts/barista_anims.py`; country coffee-culture explainers (Nepal map with district dots, trade/production bar charts, tea-vs-coffee scale, café size tiers, opportunity cards; reuses barista_anims' at()): `scripts/nepal_anims.py`; "X vs Y" head-to-head explainers (round scoreboards with +1 points and DRAW stamps, top-view cups with heart/rosetta art, takeaway lid, ✗ limit cards, numbered hand-off steps, timer; reuses barista_anims' at()): `scripts/connection_anims.py`; coffee-processing / farm-to-bean explainers (coffee cherry cut open with labelled layers, cherries drying dark, beans with a coloured mucilage coat, fermentation tanks open/sealed/CO₂, flavour cards per method, coffee bag label, recap table; reuses at(), species_anims' map and pin): `scripts/process_anims.py`; coffee roasting explainers (illustrative roast curve with charge/turning point/first crack/development markers, DRYING | BROWNING | DEVELOPMENT stage bar, beans in any roast colour, toast analogy, scales and scoop for the caffeine myth, espresso/filter/omni bags; `--check` lists at() words missing from their line): `scripts/roast_anims.py`; coffee tree life cycle (seed, soldier/butterfly stages, nursery, flowers, pollination, ripening, pruning, stumping, life-cycle wheel): `scripts/tree_anims.py`; after every render check for empty screens with `scripts/blank_scan.py` (lessons 62–63); thumbnails: `scripts/thumbnail_photo_split.py`, `scripts/thumbnail_career.py`, `scripts/thumbnail_versus.py` (two stacked photos with a VS disc + profile cut-out; `VS_TEXT=↓` turns it into a before → after pair); CapCut voice exports → one mp3 per line: `scripts/align_capcut.py`; both have `--stills` to check layouts as PNGs before a full render) (add a scene function per explainer, timed to the words) and are used as normal clip sources;
- **9:16 cut of a long video:** add `"size": [1080, 1920]` and `"burn_captions": true` to a copy of project.json (clip focus as a 4th value, e.g. `["R", 3, 5, 0.38]`); see lessons 45.
- overlays: `lower_third` for step titles, `badge` for verdicts (SOUR / BALANCED), `panel` (rows revealed one by one by repeating it with `revealed` 0…n; more than 4 rows or `"compact": true` → one line per row, up to ~8) and `slider` for explainers over a blurred background (`"blur": true`), `x` for mistakes;
- label illustrative numbers on screen ("EXAMPLE DIAL-IN") when the shot isn't his;
- `section_ends` = lines after which a section changes (longer pause); `end_screen` 20 s; `chapters` = segment index → name; `captions` = spoken text per line (makes the SRT).

Run `python3 scripts/edit_video.py project.json --plan` (timeline only), then render 2–3 representative segments with `--only 0,8,21` and look at stills before the full render (≈ 6–8 min for 5–6 min of video, run in the background). Re-render a fixed segment with `--only N` — it re-assembles without redoing the rest.

**Verify before sending:** ffprobe (1920×1080, 30 fps, h264 + aac), loudness ≈ −14 LUFS (`ebur128`), a 40-frame overview sheet (`fps=1/8.5,scale=384:216,tile=8x5`) checked for wrong shots, covered faces, text overlaps; end-screen audio present.

## 6 · Thumbnail
Pull stills with `ffmpeg -ss T -i clip -frames:v 1` (contrast shot + Sunil's reaction face), then `scripts/make_thumbnail.py thumb.json`. Look at the 1280×720 **and** the 320 px preview: both subjects fully visible, Sunil not covering the key object, 2–5 word headline readable small. Upload the 1280×720 JPG (<2 MB).

**Standard Barista Academy thumbnail (approved by Sunil, Day 1). Build this one first for every episode.** It is layout E in `scripts/thumbnail_options.py`, and the final Day 1 version is `youtube-strategy/thumbnails/day1/`:
- the title across the top in 2–3 words (cream + amber, e.g. "DIAL IN ESPRESSO");
- two photo tiles in the centre: the bad result with a red **BAD SHOT** pill and the good result with a green **GOOD SHOT** pill (rename the labels to fit the topic);
- Sunil cut out on both sides: his grimace with a red ❌ on the left and his thumbs-up with a green ✅ on the right;
- a small line listing the video's steps or categories (e.g. DOSE · RATIO · PUCK PREP · TIME · GRIND);
- a two-tone series badge at the bottom: **BARISTA ACADEMY** (amber) **| EP-N** (red); bump N each episode.
Save the final thumbnail to `youtube-strategy/thumbnails/dayN/` and commit it, because `production/` is not in git.

Then also offer 3–4 alternative layouts, each showing the video's goal visually, for Test & Compare: (Sunil prefers this over a single design). `scripts/thumbnail_options.py <assets> <out>` is the Day 1 set — copy and adapt it:
- A · transformation: bad result → good result, Sunil's grimace on one side and his thumbs-up on the other;
- B · the goal numbers as three photo tiles with arrows (e.g. 18 g IN → 36 g OUT → 25–32 SEC) plus a big cut-out of Sunil;
- C · the problem and its fix: a big question ("SOUR SHOT?") over a dramatic close-up, with a green fix pill and a small tile showing the fix;
- D · checklist: the video's steps with green ticks next to the end result.
Cut Sunil out with `rembg` (`pip install rembg onnxruntime`; its model downloads once from github.com) and give the cut-out a white sticker outline. Find a reaction for each mood in his clips (grid frames at 2–5 fps). Make sure each tile's photo matches its label (grinder → dose, scale → yield, extraction → time). Check `options_320px.jpg`, then send the options plus the small preview and let him choose (or use YouTube Test & Compare with 3).

## 7 · Upload package
Write `youtube-strategy/NN-dayX-youtube-upload-package.md` following `references/upload-template.md`: files table, title (+ Test & Compare options), description with the **chapters from the render** (`out/chapters.txt`), watch-next links taken from `data/videos.json` (never invent video IDs), stock + music credits, notes (starting points, not sponsored, AI voice), tags ≤ 500 characters (count them), every Studio setting, SRT upload, end screen mapped to the drawn boxes, cards, schedule (Mon/Thu 16:00 GMT+3), pinned comment, community post, Instagram/Facebook, website admin step, 48 h/7-day checks.

Send the video, thumbnail, SRT and upload guide with SendUserFile; commit text files and push. Report credits spent and anything he must check (placeholder links, rights, the AI-content label).
