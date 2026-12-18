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

# Lessons from Video 2 (Every espresso drink explained, Dec 2026)

11. **Ask which cup is which drink** before writing captions: Sunil's tall mug = latte, wide heart cup = flat white, and the clear Starbucks cup was a cappuccino poured over to *show the foam level* (not an iced drink). One AskUserQuestion round settled it.
12. **Rewrite lines the footage can't show** before generating the voice: the "lift the cappuccino" test became "pour a cappuccino into a clear cup and look how much is foam"; "all 8 side by side" became a lineup graphic (he only had 4 drinks in the lineup).
13. **People in photos:** a colleague appeared in one photo; ask before showing anyone else (he agreed).
14. **Stock that worked** for drinks he couldn't film: crema close-up, espresso dripping, hot water into a mug + espresso into a cup (Americano), espresso over chocolate (mocha), whipped-cream drink, latte-art pours, café counter/menu (teaser). Avoid tea/pour-over/filter clips for espresso drinks.
15. `panel` overlays with more than 4 rows (or `"compact": true`) draw one line per row (label + description), up to ~8 rows.
16. Credits for Video 2: voice-over 70, B-roll 7 searches (7), music reused (0).
17. **Topic rule (14 Dec):** no Starbucks, chain-menu or coffee-market/price episodes. Keep Barista Academy on barista training. The next-episode tease must not name a weekday or date ("In the next episode…").
18. **"Remove the voice"** = mute the uploaded clips' own sound; only the AI voice-over and music play (the editor never maps clip audio).
19. **Cinematic explainers:** `scripts/cup_anims.py` renders animated cup diagrams (layers filling, labels, brackets) timed to the voice line; `"split"` segments in `edit_video.py` show two shots side by side with labels. Sunil asked for both; use them for every comparison.
20. Phone clips often carry 90° rotation metadata; `dims()` now swaps width/height so vertical clips get the blurred-fill frame.

# Lessons from Video 3 (How to steam milk, Dec 2026)

21. **Reuse earlier uploads first:** Sunil's older clips covered most steps: pouring milk from the carton (N5 0–3 s), wiping the wand with a cloth (N5 19–25 s), a purge burst (N6 3–5 s), a plant-milk steaming reel (N3, oat carton + top-down whirlpool), and the latte-art pour. Make contact sheets of every earlier upload before searching stock.
22. `scripts/milk_anims.py` (built on cup_anims helpers) renders the steaming explainers: microfoam vs foam magnifiers, pitcher fill line, stretch / texture wand diagrams, how much air per drink, and thermometers (sweet spot, too hot). Draw ✕ marks as lines: Inter has no ✕ glyph.
23. Short clips (3–4 s) in a long line are slowed by the editor to fill the segment; for a big-bubbles close-up this reads as a nice slow-motion.
24. Voice-over pricing: 4,900 characters in 35 lines cost 70 credits (charged per 1,000 characters of the whole job, at a lower rate than the quoted maximum). Stock searches: 6 credits. Music reused from Video 2.

# Lessons from Video 4 (Latte art, your first heart, Dec 2026)

25. **Match footage to the words, second by second.** Sunil's own heart pour (a3b8c5ba) splits cleanly: cup tilted with espresso 0–1.5 s, HIGH (surface stays brown) 1.3–5 s, LOW (white appears) 5.5–8 s, heart forms 8–10.5 s, lift ~10.7 s. Cut that one clip into the matching step lines instead of using stock pours of other patterns (tulips/rosettas) over heart-specific lines.
26. `scripts/latte_anims.py`: side-view pours (tilted bowl cup with a level liquid surface, a solid steel pitcher rotated around its spout lip, a stream), a top-down cup whose white shape morphs from a circle into a heart (parametric heart curve), and a reusable `mistake()` card (bad result + WHY + FIX with per-line timing). Run `--stills` first: it saves two frames per scene in seconds, and a full render of 16 scenes takes ~9 min.
27. **Leave out uploads branded by another business** (another academy's reel with its logo and notes), even if Sunil sends them. Say so in the upload guide.
28. **Thumbnail without a fake:** there was no real "blob" photo, so the thumbnail shows his real pour → his real heart, not an invented failure image.
29. Credits for Video 4: voice-over 70 (4,696 characters, 30 lines), B-roll 3 searches (3), music reused.
30. **Thumbnail v2 (Sunil's choice):** "HOW TO MAKE YOUR FIRST LATTE ART HEART" with a "THIS ❌ → THIS ✅" pair of cup photos he supplied and his photo cut out with `rembg` (`isnet-general-use` keeps a held cup; `u2net_human_seg` drops it), drawn before the cards so a cut edge hides behind them — `scripts/thumbnail_this_to_this.py`. Clear stray background bits from the alpha before cropping to the bbox.
31. **No-filming explainers work:** Video 5 (4 coffee species) was made only from animations (`scripts/species_anims.py`, 25 scenes), Pexels stock and Sunil's earlier clips. Time each animation's beats from the word positions in the line (char index / length × line duration) — close enough to land on the spoken word.
32. **Maps:** download Natural Earth 1:110m countries GeoJSON from raw.githubusercontent.com (public domain) and draw with `species_anims.Map`/`draw_map`; for native ranges that don't follow borders, draw a soft region and mark it "simplified" instead of colouring whole countries.
33. **Facts on screen carry their source** (caffeine: chemistry reviews; Vietnam: USDA FAS; Excelsa: Davis et al. 2025 / Kew) and illustrations that aren't to scale say so.
34. Thumbnail for species/beans videos: `scripts/thumbnail_four_beans.py` (drawn bean tiles in each species' colour + Sunil's pointing cut-out). Credits for Video 5: voice-over 70, B-roll 9 searches (9).
35. **Video 5 thumbnail v2 (Sunil's choice):** his own photos, a hand holding a coffee cherry, plus 2×2 bean photos cut from a labelled collage and relabelled in the species colours. Text: "4 COFFEE VARIETIES / YOU MUST KNOW", badge "BARISTA ACADEMY | BEAN TO CUP · EP-1". Script: `scripts/thumbnail_photo_tiles.py`.
36. **History explainers:** `scripts/history_anims.py` (24 scenes for Video 6) adds `arrow()` (a curved route that grows across a map, with an arrowhead), `route()` (a chain of arrows + pins through named stops), `stamp()` (a rubber stamp that slams down and can crack), `scroll()`, a goat and a dallah. Mark legends as legends on screen ("LEGEND" stamp, "A FAMOUS STORY" chip), and give painful history (slavery on plantations) a quiet, plain text card with no colour accents or effects.
37. **Arabic on screen:** Inter has no Arabic glyphs; use `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`. PIL shapes Arabic correctly when `features.check('raqm')` is True (it is here).
38. Thumbnail for history/journey videos: `scripts/thumbnail_route_map.py` draws the world map and the amber route with the video's own helpers, ending in a cup, plus a stamp and the series badge. Credits for Video 6: voice-over 70 (31 lines, ~4,100 characters), B-roll 5 searches (5); 12 stock clips reused from Video 5 by symlink.
39. **Workflow/technique explainers:** `scripts/workflow_anims.py` (19 scenes for Video 7) adds `gantt()` (timeline bars that grow: sequential vs overlapping steps), `ticket()` (order tickets), `station()` (a bar seen from above, items appear on cue), `pitcher()`, `cloth()`, `wand(dirty)`, `checklist()` and `dotted_path()`/`along()` for walking routes. Mark example timings "an example order, not a timing standard".
40. **Thumbnail for "wrong vs right" lessons:** `scripts/thumbnail_slow_smooth.py <frame> <out_dir> [EP-N]`: drawn messy bar (SLOW ❌, red) vs Sunil's own frame (SMOOTH ✅, green). No real person is shown on the "wrong" side. His café has branded cups and aprons: blur them with the BLUR boxes (feathered, right-panel coordinates) and check the result, as the boxes have to move for a new frame. Credits for Video 7: voice-over 56 (30 lines, ~3,000 characters), no B-roll searches; ~59 credits left afterwards.
41. **Run `--plan` only after the animations exist:** edit_video.py checks every source file first, so render the animations (in the background, ~10 min for 19 scenes) before the plan.
