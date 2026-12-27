# GBTA website

Website for **Gloria Beauty Training Academy** (GBTA): https://gloriabta.com

## Folders

```
(repo root)           ← the website itself (GitHub Pages publishes the root of `main`)
  index.html          Home
  courses.html        All 9 courses, career path, brochures, FAQ
  about.html          Story, mission, founder, accreditation strip
  international.html  International students: steps, fees, life in Sabah
  gallery.html        15 photos + 3 vertical video reels
  privacy.html        Privacy policy (needed for Facebook ads); update it if a tracker such as Meta Pixel is added
  404.html            "Page not found" page
  ms/                 Bahasa Malaysia pages (generated, see below)
  i18n/ms.json        English → BM wording
  tools/              i18n_build.py (builds ms/), i18n_extract.py
  sitemap.xml, robots.txt
  contact.html        Enquiry form (opens WhatsApp/email), address, map
  assets/css/styles.css
  assets/js/main.js   Mobile menu, WhatsApp links, enquiry form
  assets/img/         Logos, favicon, photos/ (web copies)
  assets/video/       Compressed reels + poster frames
content/              ← source material (not published)
  inbox/                            Drop new photos/videos here (emptied after processing)
  media/photos, media/video         Originals used on the site, same names as the web copies
  courses/courses-current-site.md   Course list copied from the old site
  old-site/                         Copies of the old pages + text versions
  OPEN-QUESTIONS.md                 Things to confirm with the academy
```

Plain HTML, CSS and a little JavaScript. There's no build step and no database, so it runs on any static host.

## View it locally

Open `index.html` in a browser, or run a local server:

```
python3 -m http.server 8000
```

then visit http://localhost:8000.

## Filling in the placeholders

- **Photos:** placeholders are the pink striped boxes (`<div class="ph ...">`), each labelled with the photo it needs. New uploads go in `content/inbox/`; once processed, the original moves to `content/media/` with the same name as its web copy. Web copies (max ~1600px, JPEG quality 80, camera/location metadata stripped) go in `assets/img/photos/`. Replace the whole `<div class="ph ...">…</div>` with
  `<img class="photo ph-3x2" src="assets/img/photos/your-photo.jpg" alt="Describe the photo" loading="lazy" decoding="async">`
  and keep the same `ph-*` shape class so it crops to fit. To move the crop's focus, add `style="object-position: 50% 30%"` (horizontal % then vertical %).
- **Missing facts:** fees, intakes, durations, language and hours are deliberately left off the site (asked on WhatsApp). They're tracked in `content/OPEN-QUESTIONS.md`. If you add one, the `.tbc` style (gold dashed box) is still available for marking unconfirmed text.
- **Videos:** short clips are hosted on the site in `assets/video/` (compressed to 540px wide with ffmpeg, plus a `-poster.jpg` frame). They load only when someone presses play. Longer videos are better on YouTube: copy the `data-yt="EhpMSFPT5jU"` block in `gallery.html` and change the video ID.
- **WhatsApp number:** set once in `assets/js/main.js` (`WA_NUMBER`). The `wa.me/60168321382` links in the HTML are the fallback when JavaScript is off.

## Bahasa Malaysia version (`ms/`)

The BM pages in `ms/` are **generated** from the English pages. Don't edit them by hand.

1. Edit the English page (e.g. `courses.html`).
2. Run `python3 tools/i18n_build.py`.
3. If it lists untranslated text, add the BM wording to `i18n/ms.json` (`"strings"`: English → BM; `"keep"`: text that stays the same, like phone numbers) and run it again.

The script also keeps the EN | BM switch, the language tags for Google and the sitemap in sync.

## Shared header and footer

Every page carries its own copy of the header, footer and icon set. To change the menu or contact details, edit every page (a find-and-replace across `*.html` is easiest).

## Publishing (GitHub Pages + gloriabta.com)

**Just push to `main`.** GitHub Pages ("Deploy from a branch", `main` / root) republishes the site within a minute or two. No build step; `.nojekyll` tells GitHub to serve the files exactly as they are.

`content/` is git-ignored because it holds internal notes, the old-site archive and original media. Keep it on your computer (or in a separate private repo).

Already set up: custom domain `gloriabta.com`, Namecheap DNS (4 GitHub `A` records + `www` CNAME to `hexsauce.github.io`), HTTPS certificate.

To-do after launch:
- Tick **Enforce HTTPS** in repo Settings → Pages if it isn't already.
- Put https://gloriabta.com on the GBTA Facebook page and Google Business Profile.
- Add the site in Google Search Console and submit `https://gloriabta.com/sitemap.xml`.
- Paste the link into WhatsApp/Facebook once to check the preview card (uses `assets/img/og-image.jpg`).
