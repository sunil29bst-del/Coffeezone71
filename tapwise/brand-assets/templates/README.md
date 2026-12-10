# TapWise — Video & Post Branding Kit

Ready-made templates for Facebook Reels and feed posts in 4 visual styles, plus transparent overlays for your video editor.
Overview sheets: `_overview-reels.png`, `_overview-posts.png`, `_overview-overlays.png`.

---

## 1. The 4 styles: when to use each

| Style | Look | Use it for | Pillars |
|---|---|---|---|
| **Bold Blue** | Brand blue, white text, navy highlight | Your *default* style: everyday tips and hidden features. The most recognisable in the feed. | Know Your Apps, Mobile Tips |
| **Night Navy** | Dark navy, tech grid, mint highlight | AI, websites, weekly roundups, polls. Feels modern and premium. | Smart Tools, Roundup, Community |
| **Clean Light** | Soft white, navy text, blue highlight | Troubleshooting, step-by-step tutorials, myth vs fact. Calm and easy to read. | Fix It, tutorials |
| **Scam Alert** | Near-black, red hazard stripe, red highlight | **Only** scam and security warnings. Using it rarely keeps it attention-grabbing. | Stay Safe |

**Rule of thumb:** Bold Blue for most posts, Night Navy for AI and community posts, Clean Light for fixes and tutorials, and Scam Alert only for warnings. Rotating styles keeps the feed varied, and the logo, fonts and highlight boxes keep it recognisable as one brand.

### Series tags (colour-coded content pillars)
| Tag | Colour | Icon |
|---|---|---|
| Know Your Apps | Blue `#4F86FF` | App grid |
| Fix It | Amber `#FFB020` | Wrench |
| Stay Safe | Red `#E5484D` | Shield |
| Smart Tools | Mint `#22D3A6` | Sparkle |
| Community | Light blue `#7FA4FF` | Chat bubble |
| Weekly Roundup | Lavender `#B9A6FF` | Newspaper |

PNG versions are in `series-tags/`, in dark and light. Put a tag on every Reel cover and the first carousel slide.

---

## 2. Reels (1080×1920)

### Files
| Folder | Contents |
|---|---|
| `reels/covers/` | Cover/thumbnail in all 4 styles (sample text, replace with your own) |
| `reels/end-cards/` | Final 2–3 s card: Follow / Save / Share, in 3 styles |
| `reels/overlays/` | Transparent PNGs: device chips, STEP 1–6, TIP / WARNING / DONE / MYTH / FACT, tap indicator, arrow, logo watermark, "Follow TapWise" lower third, full-frame overlays |
| `reels/reel-safe-zone-guide.png` | Where Facebook's buttons and captions cover your video |

### Safe zones (approximate, check in the preview before posting)
- **Top ~250 px:** app header. Keep it clear of important text.
- **Bottom ~640 px:** your caption, Page name and music. **No text or key taps here.**
- **Right ~150 px:** like, comment and share buttons.
- **Cover titles:** keep them inside the centre square (y ≈ 420–1500), because the feed may crop Reels to 4:5 or 1:1.

### Reel structure with overlays
| Time | What's on screen | Overlay files |
|---|---|---|
| 0–3 s | Hook text (big, Poppins ExtraBold, highlight box on the key words) | Series tag, device chip |
| 3–8 s | Problem or context | `frame-overlay-android.png` or `-iphone.png` for the whole video |
| Steps | Screen recording, one step per caption | `step-1…6.png`, `tap-indicator.png` on each tap, `arrow-pointer.png` |
| Result | Finished state | `callout-done.png` |
| Warning (optional) | Caution | `callout-tip.png` / `callout-warning.png` |
| Last 2–3 s | End card | `end-cards/end-card-<style>.png` or `lower-third-follow.png` |

### Caption and text settings (CapCut, VN, Canva, Meta Edits)
| Element | Font | Size (1080 px wide) | Style |
|---|---|---|---|
| Hook title | Poppins ExtraBold (800) | 100–120 px | White or navy. Key words in a highlight box using the style colour |
| Auto-captions | Poppins Bold (700) | 60–70 px | White text, navy `#0B1B3F` outline/stroke 8–10 px. Current word highlighted mint `#22D3A6` |
| On-screen labels | Poppins SemiBold (600) | 40–50 px | Use the chip and callout PNGs |
| Max text per screen | | | 6–8 words |

**Motion:** keep it simple and consistent. Pop-in at 0.2 s for callouts and steps, a quick zoom-in on each tap, and no spinning transitions.
**Audio:** clear voice first, with background music at about 10–15% volume. Use music from Meta's own sound library, which is licensed for Facebook.
**Watermark:** `logo-watermark.png` at the top-right at roughly 70–80% opacity, or use the full-frame overlay, which already includes it.

---

## 3. Feed posts (1080×1350, 4:5)

### Carousel templates (`posts/carousel/`)
Each style has 4 slide types:
1. **Hook:** series tag, big question, one-line promise, device chips, "Swipe" button, slide counter
2. **Step:** numbered step and menu path, with a screenshot area (drop the screenshot into the dashed box)
3. **Tip:** amber PRO TIP badge, the tip, and a "may look different" note
4. **CTA:** Save, Share, Follow

Typical carousel: Hook → Step × 3–5 → Tip → CTA (6–8 slides). The progress dots on the footer show the reader where they are.

### Single-post templates (`posts/single/`)
| File | Use |
|---|---|
| `did-you-know-bold-blue.png` | Quick feature fact |
| `quick-tip-night-navy.png` | Do / don't checklist (AI, safety) |
| `myth-vs-fact-clean-light.png` | Myth-busting |
| `scam-alert.png` | Scam warnings (red flags + what to do) |
| `poll-night-navy.png` | A/B/C/D comment poll |
| `weekly-roundup-night-navy.png` | Sunday roundup (replace the [brackets]) |
| `question-clean-light.png` | "Ask TapWise" community question |

---

## 4. Editing the templates

**Option A: Canva (easiest)**
1. Create a 1080×1920 (Reel) or 1080×1350 (post) design.
2. Upload the PNG template as the background, then add your own text on top in Poppins. Sample text can be covered with a shape in the background colour, or rebuild the layout using the template as a guide.
3. Set up a **Brand Kit** with the colours below and upload `logo/` files, so everything stays consistent.

**Option B: the editable HTML sources (exact match)**
`source/*.html` are the exact designs. Open one in a text editor, change the words, open it in Chrome, then use DevTools → device toolbar → set the exact size → ⋮ → **Capture screenshot**.

**Brand colours:** Blue `#1E5EFF` · Navy `#0B1B3F` · Mint `#22D3A6` · Amber `#FFB020` · Red `#E5484D` · Cloud `#F4F7FB`
**Fonts:** Poppins (headlines, 600/700/800) · Inter (body, 400/500)

---

## 5. Quality checklist before posting
- [ ] Right style for the pillar (Scam Alert only for scams)
- [ ] Series tag and device chip shown
- [ ] No text in the Reel's bottom ~640 px or right-hand button area
- [ ] Highlight box on 1–3 key words only
- [ ] Screenshots blurred (names, numbers, emails, notifications)
- [ ] Steps re-checked on the current app version
- [ ] End card or CTA slide included
- [ ] No real app logos inside your branded graphics (screenshots in tutorials are fine)

*Sample wording on the templates is for illustration. Check the steps on current app versions before publishing any of it.*
