# AUREX over Horizon — Full Project Guide

The reasoning behind every rule in `AGENTS.md`, plus the full map of what was built.
Read `AGENTS.md` first for the short version; this file explains *why* and *how*.

---

## 1. What this project is

A **design layer** (`aurex*`) bolted onto Shopify's stock **Horizon** theme. Not a fork,
not a rebuild. Horizon keeps all commerce, and AUREX restyles it.

The look: dark, flat, square-cornered streetwear. Black ground, tracked uppercase type,
zero border-radius, no shadows, edge-to-edge product grid. The theme's own CSS is
overridden, never deleted.

### Repo layout

```
/Users/mandeep/Development/shopify/
├── AGENTS.md                    ← short rules. read this first
├── AUREX_GUIDE.md               ← this file
├── RESEARCH.md                  ← design research notes
├── horizon_CUSTOMIZATION_MAP.md ← what changed vs. stock Horizon
├── .locale-backup/              ← 55 non-English locale files, moved out
├── qa/shots/                    ← gitignored curl scratch
└── horizon/                     ← THE THEME. Only this gets pushed.
    ├── AGENTS.md                ← binding Horizon contract (396 lines, read it)
    ├── .theme-check.yml         ← vendor-finding acknowledgements
    ├── assets/                  ← MUST stay flat
    ├── snippets/aurex-*.liquid
    ├── sections/aurex-*.liquid
    ├── templates/{index,collection}.json
    ├── config/settings_data.json
    └── locales/                 ← English only, on purpose
```

### The AUREX layer — files we own

Everything AUREX adds is prefixed `aurex`. Nothing else in the theme is ours to
restyle freely; see the next table for what we merely *target*.

| File | Role | Live where |
|---|---|---|
| `assets/aurex.css` | ~1080 lines, 20 numbered bands. All visual identity. | global |
| `snippets/aurex-brand.liquid` | Single render point. `@font-face` + `aurex.css`. | `layout/theme.liquid:31` |
| `sections/aurex-hero.liquid` | Homepage hero. 9 settings. | `templates/index.json` |
| `sections/aurex-editorial.liquid` | INSTANT CLASSICS editorial split. 8 settings. | `templates/index.json` |
| `sections/aurex-newsletter.liquid` | Email capture. 5 settings. | `templates/index.json` |
| `sections/aurex-page-header.liquid` | Inner-page title band. 6 settings. | `templates/collection.json` |
| `sections/aurex-footer.liquid` | Footer. Wordmark + tagline + link columns. 7 settings. | `sections/footer-group.json` |
| `blocks/aurex-footer-column.liquid` | One labelled column of links. | `aurex-footer` |
| `blocks/aurex-footer-link.liquid` | One link. Anchor when pointed, inert text when not. | `aurex-footer-column` |
| `assets/aurex-font-*.woff2` | 5 self-hosted faces, ~124 KB. | via `aurex-brand` |
| `assets/aurex-hero-placeholder.svg` | **Temporary** hero stand-in, 2.7 KB. | `aurex-hero` empty branch |
| `.theme-check.yml` | Vendor-finding acknowledgements. | validator only |

All four page sections are referenced by a template and `aurex-footer` by the footer
group, so none are orphans. `blocks/aurex-footer-*` are reached only through their
parent, which is normal for theme blocks.

### Horizon files the AUREX CSS targets

These are **vendor files**. Do not edit them to make our CSS work — fix our selector
instead. Each row was verified by grepping the theme for the class.

| Class we target | Emitted by |
|---|---|
| `.cart-title` | `blocks/_cart-title.liquid` |
| `.theme-drawer__title` | `blocks/filters.liquid` |
| `.cart-summary` | `blocks/_cart-summary.liquid` |
| `.cart-items` / `.cart-items-component` | `snippets/cart-drawer.liquid` |
| `.cart-items__details` / `.cart-items__price` | `snippets/cart-products.liquid` |
| `.cart-items__title` | `snippets/cart-disclosure-tooltip.liquid` |
| `.cart-totals` / `.cart-totals__total-value` / `.cart__checkout-button` | `snippets/cart-summary.liquid` |
| `.cart-line` | `snippets/quantity-selector.liquid` |
| `.quantity-selector` | `blocks/_product-card.liquid` |
| `.search-input` | `snippets/search-modal.liquid` |
| `.search-page-input` | `blocks/_search-input.liquid` |
| `.product-card__content` | `snippets/product-card-styles.liquid` |
| `.product-grid__card` | `snippets/card-gallery.liquid` |
| `.price-item--regular` | `snippets/price.liquid` |

**Anything not in this table is either a bug in our CSS or a CSS custom property.**
`--aurex-*` names are variables, not classes — a grep that reports them "dead" is
wrong. See section 4 for how to tell the two apart.

### Design tokens

All in `:root` at the top of `assets/aurex.css`, namespaced `--aurex-*`:

```
type      --aurex-sans --aurex-body --aurex-mono --aurex-brush
colour    --aurex-black --aurex-white --aurex-muted --aurex-dim
hairline  --aurex-hairline --aurex-hairline-strong
tracking  --aurex-track-nav --aurex-track-label --aurex-track-display --aurex-track-body
space     --aurex-gutter --aurex-space-xs..xl --aurex-header-h
motion    --aurex-ease --aurex-dur
```

Font stacks fall back to the merchant's theme fonts, so a failed font load degrades
instead of breaking layout:

```
--aurex-sans : 'Space Grotesk', var(--font-body--family)
--aurex-brush: 'Permanent Marker', var(--font-heading--family)
--aurex-mono : 'Space Mono', ui-monospace, SFMono-Regular, Menlo, monospace
```

### CSS band map

Find the band before editing. Numbers are contiguous 1–20:

```
 1 Design tokens        6 Hero                11 Editorial split
 2 Global surface       7 Product grid        12 Section rhythm
 3 Typography           8 Badges              13 Newsletter
 4 Buttons              9 Catalog header      14 Footer (14b accordion, 14c AUREX footer)
 5 Header              10 Toolbar             15 Cart drawer
                                              16 Product detail
                                              17 Marquee / dividers
                                              18 Focus visibility
                                              19 Visually hidden
                                              20 Forced light surfaces
```

Band 14 styles the vendor footer markup. Band 14c styles `aurex-footer` only and
touches no vendor class. Keep them apart: 14c is the whole of the AUREX footer's
styling and is self-contained.

Bands 15 and the search-input rules were rewritten against verified markup. Other bands
still contain selectors that match nothing — they came in with the Horizon template and
are **left alone deliberately**. Fix only what a page actually renders.

---

## 2. Prerequisites

```bash
shopify version        # Shopify CLI. Built against 4.8.4.
shopify theme list     # confirm the theme IDs below still match
```

Nothing else. **No npm, no bundler, no package.json, no test runner, no Python.**
`shopify theme check` is the gate; everything else is `grep` and `curl`.

---

## 3. How to edit

### Order of operations

1. Read `horizon/AGENTS.md` for the contract of whatever you are touching.
2. Find the owner of the behaviour. Extend it — do not add a parallel implementation.
3. **Liquid first, then CSS.** Aurex styles target classes Horizon already emits, so the
   markup has to exist before the rule means anything.
4. `shopify theme check`.
5. Push.
6. Verify against the real storefront over a password session (section 4).

### Cascade order is load-bearing

`aurex-brand` renders **after** `snippets/theme-styles-variables` and
`snippets/color-palette` in `theme.liquid`. That is deliberate: `aurex.css` overrides
theme tokens, so it must come later in the cascade. Move it earlier and every `:root`
override silently loses. Do not reorder it.

### Adding a token

```css
:root {
  --aurex-header-h: 64px;
}
```

### Adding a section

Copy the closest existing AUREX section. Each one has, without exception:

- a `{% comment %}` contract block naming the region, its responsibility, and an
  `@example` invocation
- `{% schema %}` with `name`, `settings`, `presets`
- `{{ block.shopify_attributes }}` on the block wrapper
- section-scoped styles keyed off `#shopify-section-{{ section.id }}`

Then register it in `templates/index.json` or `templates/collection.json`.

### Showing a built-in image

An `image_picker` setting **cannot** hold a theme asset — it only accepts a
Shopify-hosted image. So a theme asset must be emitted from Liquid:

```liquid
<style>
  #shopify-section-{{ section.id }} .thing {
    background-image: url('{{ 'aurex-hero-placeholder.svg' | asset_url }}');
  }
</style>
```

Put it in the **empty branch** of the `image_picker` so a real merchant photo silently
replaces it. That is exactly what `aurex-hero` does.

### JSON here is JSONC

`config/settings_data.json`, `sections/{header,footer}-group.json` and
`templates/{index,collection}.json` all open with a `/* ... */` banner. Strict parsers
reject them. Read with `grep`; do not parse.

```bash
grep -n 'product_card_size' horizon/templates/collection.json
grep -n 'cart_type' horizon/config/settings_data.json
```

Schema inside `{% schema %}` blocks is strict JSON, but sits between Liquid tags.

---

## 4. How to test

One validator. It is the gate.

```bash
cd horizon
shopify theme check
```

**Target: `311 files inspected with no offenses found.`**

Current baseline is clean. Anything else is a regression you introduced.

### Acknowledged vendor findings

`.theme-check.yml` suppresses 6 warnings that are not fixable without breaking the
theme. Do not "fix" these; do not delete the config.

| File | Offense | Count | Why it stays |
|---|---|---|---|
| `sections/header.liquid` | `ExcessiveSettingsCount` | 1 | 42 settings vs. max 40. Clearing it means deleting settings or splitting the section — both break saved merchant config, and it is composed as one section in `header-group.json`. |
| `snippets/divider.liquid` | `UnusedDocParam` | 5 | False positives. All five params are genuinely read at lines 22, 23, 33, 35, 37. |

### The config format trap

Biggest time sink in the project. Three plausible shapes were tried:

```yaml
# ✅ CORRECT — per-check, nested ignore list of paths
ExcessiveSettingsCount:
  ignore:
    - sections/header.liquid
```

```yaml
# ❌ CRASHES: "i.replace is not a function"
ignore:
  - path: "sections/header.liquid"
    ignored_patterns:
      - ExcessiveSettingsCount

# ❌ ALSO CRASHES
ignore:
  - "sections/header.liquid":
      - ExcessiveSettingsCount
```

```yaml
# ⚠️ PARSES but suppresses nothing — do not use
overrides:
  "sections/header.liquid":
    - ExcessiveSettingsCount
```

Symptom of a bad config: **zero output**, just a minified stack trace. No findings
summary. If `theme check` errors instead of summarizing, move the config aside and
rerun for a real baseline before debugging anything else.

### Secondary check — dead selectors

No script. Do it by hand:

```bash
cd /Users/mandeep/Development/shopify
grep -o '\.aurex-[a-z0-9-]*' horizon/assets/aurex.css | sort -u   # what you wrote
grep -rn 'the-class-name' --include='*.liquid' horizon/           # did anything emit it?
```

Always strip custom properties from the candidate list first, or you will "find" dozens
of false positives:

```bash
cd /Users/mandeep/Development/shopify
# classes only — drop --custom-props and comments, keep real selectors
grep -vE '^\s*(\*|/\*)' horizon/assets/aurex.css \
  | grep -oE '\.[a-zA-Z][a-zA-Z0-9_-]*' | sed 's/^\.//' | sort -u > /tmp/sel.txt
while read -r c; do grep -rq "$c" horizon/ --include='*.liquid' || echo "dead: .$c"; done < /tmp/sel.txt
```

Read the output with judgment — a miss is not proof of a dead selector:

- classes added by JS live in `assets/*.js`, not Liquid
- classes gated on settings only appear when that branch renders
- classes built by interpolation never appear literally

**Scope discipline:** a dead selector that arrived with the Horizon template is not
automatically ours to fix. Only change selectors for markup the storefront actually
renders. The footer and cart drawer were fixed because those surfaces are visibly wrong;
the remaining unreviewed bands are not a work queue.

### Verifying the live storefront with curl

**Playwright was used, then removed at the user's request. Do not reintroduce it.**
There is no `qa/venv` and no Python.

The store is password-protected. Plain `curl` returns the password page, so every
assertion silently passes against the wrong HTML. Establish a session first:

```bash
cd qa/shots

# 1. GET the password page to establish cookies
curl -s -c jar.txt -b jar.txt -o /dev/null \
  https://ab0s0p-hh.myshopify.com/password

# 2. POST the password, following redirects
curl -s -c jar.txt -b jar.txt -L -o home.html \
  -d 'form_type=storefront_password&password=<pw>&utf8=%E2%9C%93' \
  https://ab0s0p-hh.myshopify.com/password

# 3. Fetch the storefront with the session
curl -s -c jar.txt -b jar.txt -L -o home.html \
  -w 'final=%{url_effective}\n' \
  https://ab0s0p-hh.myshopify.com/
```

**Assert `final=/`.** If it reads `/password`, the session failed and everything you are
reading is the password page. A positive check: `grep -q shopify-pc__password home.html`
should find **nothing**.

Two things that will waste your time if you forget them:

- **Asset URLs are protocol-relative** — `//host/cdn/shop/t/<id>/assets/...`. Match with
  a `//`-tolerant regex and prefix `https:` before requesting.
- **Every asset URL carries a `?v=<hash>` cache-buster.** Strip it before comparing URLs,
  or nothing matches.

```bash
grep -oE "//ab0s0p-hh\.myshopify\.com/cdn/shop/t/[0-9]+/assets/aurex-font-[a-z0-9-]+\.woff2" \
  home.html | sort -u | sed 's|^|https:|' > urls.txt
while read -r u; do curl -s -o /dev/null -w '%{http_code} %{content_type}\n' "$u"; done < urls.txt
```

Clean up `qa/shots/` afterwards; it is gitignored scratch.

---

## 5. How to apply

### Themes

| Theme | ID | Status |
|---|---|---|
| Horizon | `159407341723` | **LIVE.** Published in place. The only rollback point. |
| Development | `159409733787` | `[development]`. Push-to allowed. |

```bash
cd horizon && shopify theme check                              # always first
shopify theme push --theme 159409733787                        # dev, safe stop
shopify theme push --theme 159407341723 --allow-live --force   # live
```

### Deployment facts that will bite you

- **You cannot publish or duplicate the development theme.** Shopify marks it
  `[development]`; the CLI has no override. Don't spend time on it.
- The live theme is modified **in place**. Pushing to live *is* how changes ship. There
  is no stage-then-review flow.
- **Local deletions propagate.** Removing a local file removes it from the theme —
  including templates that `settings_data.json` still references.
- A flat-`assets/` violation fails the **whole** push, not just the offending file.

### Git

**No remote is configured.** All commits are local. Never report a remote push as done.

```
5ec64a7  Drop the hand-rolled validators in favour of shopify theme check
a8190bd  Fix dead CSS selectors, remove unsafe reveal, pin commerce settings
e88b57f  Add AUREX dark streetwear layer to Horizon theme
```

---

## 6. Traps

Each of these broke something at least once.

**Liquid in a `.css` asset.** `{{ ... | asset_url }}` inside a `.css` file is not
guaranteed to render. `src:` stays literal, the browser requests garbage, every font
404s. Horizon has zero precedent for it — it ships fonts via
`{{ settings.type_*_font | font_url }}` on `font_picker` settings. Emit `@font-face`
from a `.liquid` file, where Liquid always renders.

**Hand-written preload tags.** `<link rel="preload" as="font">` raises `AssetPreload`.
Use the filter, as `snippets/fonts.liquid` does:

```liquid
{{- url | preload_tag: as: 'font', type: 'font/woff2', fetchpriority: 'low' -}}
```

**Settings are a public API.** Never change an ID, type, option value, or meaning. Saved
config stops applying with no error — the setting just reverts to default.

**Invalid enum values.** Both of these failed a push: `style_class: "link"` (not a valid
`style_class`) and `mobile_card_size: "100cqw"` (not a valid card size).

**Range steps.** Range settings cap at step 101. A range with `step: 1, max: 500` fails
validation. Split it or raise the step.

**`block_order`.** Must match the rendered tree. Static blocks must not be listed and
must carry `static: true`. A stale `block_order` fails the push.

**Richtext `class`.** Richtext settings do not accept a `class` key. Use a style setting
and apply the class from the template.

**Liquid scope in forms.** `form.posted_successfully` and `form.errors` exist only inside
`{% form %}`. Hoisting the check above the tag yields `UndefinedObject` — that is why
`aurex-newsletter` keeps its status markup nested.

**Reserved translation keys.** `names.*` collides with reserved names;
`t:names.products` failed `TranslationKeyExists` despite existing. Renamed to
`names.aurex_products_fallback`.

**Product grid columns.** Horizon uses
`repeat(auto-fill, minmax(product_card_size, 1fr))` — **there is no column-count
setting.** For 7 columns at 1915px: `1915 / 7 ≈ 273`, so `product_card_size: "medium"`
(260px) with 0 gap. CSS targeting `.product-grid--grid` does nothing — that class is
never emitted. Use the settings.

**Reveal animations.** Never ship `opacity: 0` waiting for a JS hook. If JS is slow or
fails, content is invisible. An `.aurex-reveal` block was removed for exactly this.

**Minified CSS on serve.** Shopify minifies CSS assets: comments are stripped, `::after`
arrives as `:after`, and multi-line rules collapse onto one line. Two consequences:

- Grep served CSS with `grep -o '\.selector'` (leading dot, no substring match). A bare
  `grep -qF cart-drawer__heading` matches the *comment* that names the old selector and
  reports a false "still present".
- Rules that wrap in the source are one line when served. Use `grep -A3` locally; do not
  expect a single-line `grep -oE 'selector \{[^}]*\}'` to match inline HTML.

To check served CSS, fetch it once and reuse the file:

```bash
URL=$(grep -oE "//[^\"')]*assets/aurex\.css[^\"')]*" home.html | head -1 | sed 's|^|https:|')
curl -s "$URL" > s.css
grep -qo '\.cart-items__price' s.css && echo present || echo MISSING
```

**Offense counting.** Theme Check prints one message per rule occurrence, not per file.
Trust the summary line, not the message count.

**Image placeholders as defaults.** An `image_picker` cannot default to a theme asset —
it only stores a Shopify-hosted image. Built-in art must come from Liquid (section 3).

---

## 7. Commerce settings that are pinned

Verified and locked in `config/settings_data.json`. Preserve them.

```
cart_type                            = "drawer"
show_accelerated_checkout_buttons   = true
currency_code_enabled_cart_total     = true
currency_code_enabled_cart_items     = true
currency_code_enabled_product_cards  = true
currency_code_enabled_product_pages  = true
type_body_font                       = "inter_n4"
type_heading_font                    = "inter_n7"
```

```bash
grep -nE 'cart_type|accelerated|currency_code_enabled|type_body_font|type_heading_font' \
  horizon/config/settings_data.json
```

Also deliberately preserved: native product forms, variant IDs, availability, quantity
rules, accelerated-checkout behaviour, checkout submit semantics. Policies come from shop
data, not theme locale.

---

## 8. Current state

| Item | Status |
|---|---|
| `shopify theme check` | **Clean** — 311 files, 0 offenses |
| Fonts on live CDN | **Verified** — all 5 return `200 font/woff2` |
| Hero placeholder on live | **Verified** — `200 image/svg+xml`, 2747 bytes |
| Cart drawer + search CSS | **Fixed** — 18 selectors verified against markup and on served CSS |
| Live theme | Pushed — AUREX layer, fonts, placeholder, cart/search fixes |
| Git | 3 local commits, no remote. **New work uncommitted.** |
| Playwright / Python | **Removed** at user request. Do not reintroduce. |
| Visual QA | **Incomplete** — grid, cart drawer, mobile, RTL unverified |
| Unmatched selectors | 39, left alone by design (came with the template) |

### Footer structure

```
aurex_footer (aurex-footer)
├── col_shop      → aurex-footer-column "Shop"
│   └── shop_all       → aurex-footer-link  "/collections/all"
└── col_studio    → aurex-footer-column "Studio"
    └── studio_contact → aurex-footer-link  "/pages/contact"
footer_utilities_jLGE8U (footer-utilities)
├── footer_copyright_jweRK8   → footer-copyright
├── footer_policy_list_VCdnpa → footer-policy-list
└── social_links_Ew63Kq       → social-links
```

The stock `footer` section is **not composed**. Its columns are `menu` blocks, and a
`menu` block renders nothing unless a store navigation menu is assigned — which is why
the earlier four-column version showed the same lone "Search" link under four headings.
`aurex-footer-column` takes its links per block instead, so a column is editable the
moment the section is added.

`aurex-footer-link` resolves its destination **first-non-blank** across `link`,
`page`, `collection`, then renders an `<a>` when one resolved and inert `<span>` text
when none did — the same gate `blocks/_card.liquid` uses. Pickers beat a typed handle
because `horizon/AGENTS.md` requires resource pickers for merchant-selected pages and
collections; first-non-blank keeps the typed `link` field authoritative for external
URLs.

**Only two links are seeded, because the store owns only two real destinations.**
From the password-authenticated sitemap: 1 page (`/pages/contact`), 1 collection
(`/collections/frontpage`), 2 demo products (`blue`, `white`); `/collections/all` is
the platform-guaranteed fallback. The earlier labels New arrivals, Best sellers, Our
story and Stockists had no matching resource and were dropped rather than pointed at
something unrelated or left as dead text. Add columns and links in the editor as real
collections and pages appear.

Band 14c sets no `background-color` on `.aurex-footer`, on purpose:
`.shopify-section:not(.header-section) :is(.section)` in `base.css` forces any
`.section` to `background: transparent`, so such a declaration loses. The black stage
comes from the `html`/`body` rules in band 2. Vendor `.footer` / `.footer-utilities`
need `!important` for exactly this reason — do not copy that into 14c.

### Why the social icons were invisible

`blocks/social-links.liquid` gates its whole output on `has_profile`: at the bare root
domain that is false, so the section rendered nothing at all — no wrapper, no icon, no
`<a>`. The same gate is inside `_social-link`, so it is not a wrapper-height or
`display` problem. A root-domain Instagram URL is still an Instagram URL; the profile
is looked up from the store, not from the handle. Set the URLs (`social_links_Ew63Kq`
now holds `instagram_url` for `aurex.co.inn` and an empty `youtube_url`).

### Known-dead code

- `data-parallax` on `.aurex-hero__media` — no JS reads it, so the `will-change: transform`
  beside it never fires. Left alone: harmless, and it came in with the template.
- `.aurex-hero__placeholder` intentionally exists; remove it and its SVG once real hero
  art is in place.
- Unverified selectors remain in bands 4, 5, 7, 9, 10, 16. Left alone by design — see
  section 4, "scope discipline".

### Open items

1. Commit the font work, `.theme-check.yml`, hero placeholder, and docs.
2. Add footer columns and links as real collections and pages are created.
3. Visual QA: footer, grid density, cart drawer, mobile, RTL.
4. No AUREX imagery or demo products supplied — catalog work is blocked on assets.