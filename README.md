# App public pages and official site

This public repository is published with GitHub Pages at `https://2jtxggd-tech.github.io/`. It holds two kinds of files:

- **Site-owned pages** (canonical here): the shared top, one page per product, and `404.html` (and the Apps and Games
  lists, which are switched off for now).
  They are written by `scripts/build_site.py` from the tables in that script, and styled by `assets/*.css`.
- **Mirrored pages** (canonical in each app's private repository under `docs/`): every privacy policy and support
  page. They are copied here unchanged and must stay byte-identical to their canonical copy. Nothing here edits them.

No framework, no build service, no JavaScript: the committed HTML is what GitHub Pages serves.

## Published URLs

These URLs are registered in App Store Connect or given to users. Never move or change them here.

### Arrow Scroller

- Privacy Policy: https://2jtxggd-tech.github.io/privacy-policy.html
- Support: https://2jtxggd-tech.github.io/support.html

### NineClip

- Privacy Policy (Japanese): https://2jtxggd-tech.github.io/nineclip/privacy-policy.html
- Support (Japanese): https://2jtxggd-tech.github.io/nineclip/support.html
- Privacy Policy (English): https://2jtxggd-tech.github.io/nineclip/en/privacy-policy.html
- Support (English): https://2jtxggd-tech.github.io/nineclip/en/support.html

### Sunlit Cats: Reversi (ねこのひだまりリバーシ; English renamed from Sunbeam Cats: Reversi on 2026-12-08, from ねこリバーシ / Cat Reversi on 2026-11-27), not yet published

- Privacy Policy: `nekoreversi/privacy-policy.html`, and the same page in `nekoreversi/en/`, `nekoreversi/zh-Hant/`, `nekoreversi/ko/`
- Support: `nekoreversi/support.html`, and the same three language folders

### app-ads.txt (AdMob), not yet published

- `app-ads.txt` at the site root lists the sales AdMob publisher ID (`DIRECT`, Google's certification ID `f08c47fec0942fa0`).
  AdMob takes only the hostname of the App Store marketing URL and looks for `https://<hostname>/app-ads.txt`, so the file
  must stay at this root; the marketing URL itself may point to a product page. Added 2026-12-07; the development AdMob
  account is not listed.

## Source of truth

| Public path | Canonical copy |
| --- | --- |
| `privacy-policy.html`, `support.html` | `2jtxggd-tech/ArrowScrollerSafari:docs/privacy-policy.html`, `docs/support.html` |
| `nineclip/privacy-policy.html`, `nineclip/support.html`, `nineclip/en/…` | `2jtxggd-tech/NineClip:docs/…` |
| `nekoreversi/{,en/,zh-Hant/,ko/}privacy-policy.html` and `support.html` | NekoReversi `docs/…`, written by its `scripts/render-public-pages.py` |
| `.nojekyll` | this repository |
| `index.html`, every other page `scripts/build_site.py` writes, `assets/` | this repository |

`index.html` at the root used to be a copy of Arrow Scroller's `docs/index.html`. With the shared site it is the shared
top and is owned here. Arrow Scroller's `docs/index.html` is no longer copied, and its product page is `arrowscroller/`.
Arrow Scroller's support page links to `index.html` ("Home"), which now opens the shared top.

## Layout

```text
index.html, en/                 shared top (ja, en): one band per work, newest first
apps/, games/ (+ en/)           Apps and Games lists; not built while LIST_PAGES is off
<product>/index.html            product page in its first language; other languages in <product>/<lang>/
<product>/[<lang>/]privacy-policy.html, support.html   mirrors, beside the product page in the same folder
404.html                        GitHub Pages' page for a missing address
assets/site.css                 shared frame, both divisions' colors, each work's own colors (`.tone-<slug>`), the top
                                (Games pages need only this and games.css)
assets/apps.css, games.css      the two divisions' looks
assets/icons/<product>.png      app icons, 256 px, the same artwork as on the App Store
scripts/build_site.py           writes the site-owned pages
scripts/check_site.py           checks before a commit
```

- The top shows every work as one band, in the order of `PRODUCTS` (newest first): its icon, name, kind, tagline, its
  one picture, a button to its store once it is on sale, and a link to its page. It lists released or about-to-be
  released works only: no roadmap, no work in progress, no donation or support-the-developer links.
- Each product keeps its `division` (`apps` or `games`): it is on its band and page as a class, and it picks the
  page's style sheet. The Apps and Games list pages are off (`LIST_PAGES = False` in `scripts/build_site.py`), so no
  page links to them and their files are not in the repository. When the top no longer holds every work comfortably
  (about seven), set it to `True` and rebuild: the lists, their header and footer links and the "back to the list"
  links return.
- Product URLs are flat (`/nekoreversi/`, `/nineclip/`), never `/games/nekoreversi/`. A URL given to App Store Connect
  or printed in an app stays the same whichever list the product is under. Arrow Scroller's two pages stay at the root.
- The first language of a page has no language folder; others are `en/`, `zh-Hant/`, `ko/` below it. The shared top and
  the two lists are in Japanese and English; a product page has its app's languages. A link to a page that lacks the
  current language goes to that page's English version.
- Mirrored pages link to their product page as `index.html` in the same folder, so every language folder of a product
  with mirrored pages also has a product page.
- Drawings are code, not images: Cat Reversi's board uses the game's own cat shape (`RoundCat.swift` in that app),
  Arrow Scroller's ▲ ■ ▼ panel and NineClip's nine slots are HTML and CSS.

## Add a product

1. In the app's repository, write its privacy policy and support pages under `docs/` (copy the shape of an existing app)
   and commit them there.
2. Copy only those page files to `<slug>/` here (and `<slug>/<lang>/`), unchanged.
3. Add the app icon as `assets/icons/<slug>.png` (256 × 256: `sips -Z 256 <1024 px icon> --out assets/icons/<slug>.png`).
4. Add one entry at the top of `PRODUCTS` in `scripts/build_site.py`: `slug`, `division` (`apps` or `games`), `langs`,
   the words (from the app's store metadata), the paths of its mirrored pages, and `store` once it is on sale (with
   `store_label` when the store is not the App Store). Its band on the top comes from this entry.
5. Give it its own colors if it has them: a `.tone-<slug>` block in `assets/site.css`, light and dark, taken from its
   icon or screen. Without one it wears its division's colors. Its picture is one of the drawings in
   `art_html` (`hero`); a new kind of picture is a new drawing there.
6. Add its mirrored pages to `MIRRORS` in `scripts/check_site.py`.
7. Run `python3 scripts/build_site.py`, then `python3 scripts/check_site.py`, then look at it locally
   (`python3 -m http.server 8765 --bind 127.0.0.1`, open `http://127.0.0.1:8765/`) at phone, tablet and desktop widths.

## Names, contact and what may be published

- The brand or trade name is not decided. While `BRAND` in `scripts/build_site.py` is `None`, the header shows the
  plain words "アプリとゲーム / Apps and games" where a name would go, and the footer prints no copyright holder. Set
  it there only, once the name is chosen. Site-owned pages print no personal name; each app's mirrored pages follow
  that app's own decision.
- The shared support address is `CONTACT` in `scripts/build_site.py` (`utapps.support@gmail.com`). Arrow Scroller also
  keeps its own address on its support page.
- Keep the app repositories private. Do not add app source, screenshots, builds, credentials, or App Store Connect
  material here. App icons, the same artwork the App Store shows, are allowed in `assets/icons/`.

## Moving Games to a brand of its own later

Games pages use only `assets/site.css` and `assets/games.css`, and their footer names no Apps product. To move them,
copy `games/` (when the list pages are on), each game's folder, those two style sheets and the icons to the new site, and set its own `BRAND`,
`CONTACT` and `BASE_URL`. Then update each game's privacy and support URLs in App Store Connect. GitHub Pages cannot
redirect, so leave a short page at each old address that links to the new one.

## Open design notes

Owner feedback on the one-page top (2026-11-26), not yet acted on:

- NineClip's picture, nine numbered boxes, reads like a numeric keypad and does not say what the app does. Replace it
  with a picture of the real palette (for example a screenshot of it).
- Arrow Scroller's picture: consider using its App Store images instead of the drawn ▲ ■ ▼ panel.
- Both need a decision first: "Names, contact and what may be published" below allows no screenshots today. Finished,
  released apps' screenshots may be allowed later (owner, 2026-11-26), but that rule has not been changed yet.

## Update checklist

1. Update and review the files in the app repository (mirrors), or in `scripts/build_site.py` and `assets/` (site).
2. Copy only the published page files into this repository; for site pages run `python3 scripts/build_site.py`.
3. Run `python3 scripts/check_site.py`. It checks that protected pages are unchanged, that mirrors are byte-identical
   with their canonical copies (when the app repositories sit next to this one), and that every local link, anchor and
   hreflang resolves.
4. Commit to `main` only after the owner approves publishing.
5. Verify that an unauthenticated `curl -I -L` returns `200` for every Privacy and Support URL and for the new pages.
