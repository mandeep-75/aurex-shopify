# AGENTS.md

AUREX storefront layer over the Shopify **Horizon** theme. Not a fork — Horizon keeps
all commerce, AUREX restyles it.

Repo root: `horizon/` (the theme, and the only thing pushed), the design layer
(`assets/aurex*`, `snippets/aurex-*`, `sections/aurex-*`, `templates/*.json`), and
notes (`RESEARCH.md`, `horizon_CUSTOMIZATION_MAP.md`, `AUREX_GUIDE.md`).

**Read `horizon/AGENTS.md` before touching Liquid, schema, CSS or JS.** It is upstream
Horizon's authoring contract and is binding — its setting-ID, section-rendering and
stylesheet-subsetting rules outrank anything here.

## Commands

```bash
cd horizon
shopify theme check                              # the ONLY validator. Target: 0 offenses.
shopify theme push --theme 159407341723 --allow-live --force   # pushes the LIVE theme
```

```bash
# is this selector real? pick a class out of aurex.css, then grep for it
grep -rn 'the-class-name' --include='*.liquid' ../horizon/
```

No test suite, build step, package manager, linter, or **Python**. Do not add scripts.
`shopify theme check` is the gate; everything else is `grep` and `curl`.

## Hard rules

- **`assets/` must stay flat.** Shopify rejects the *entire* push with
  `Theme files may not be stored in subfolders`. Flatten and prefix instead —
  `assets/aurex-font-space-grotesk-var.woff2`. Never `mkdir assets/fonts`.
- **Never change setting IDs, types, option values, block IDs, or their meaning.**
  Saved merchant config stops applying silently — no error, just a reset to default.
- A finding only clearable by restructuring vendor code gets **acknowledged in
  `.theme-check.yml`, not "fixed"**. Setting IDs and single-section composition win.
- The live theme is published **in place**. Theme `159409733787` is `[development]`:
  push-to works, publish and duplicate are blocked by Shopify with no override. Only
  `159407341723` is a rollback point.
- Local file deletions propagate on push. Deleting a template orphans any
  `settings_data.json` reference to it.
- No git remote is configured. Commits are local only — never claim a push happened.
- **No Playwright.** Removed at the user's request; there is no venv. Use `curl`.

## `.theme-check.yml` format

Per-check, with a nested `ignore` list of paths. This is the only form that parses:

```yaml
ExcessiveSettingsCount:
  ignore:
    - sections/header.liquid
```

Traps, all hit here:

- `ignore: [{path: ..., ignored_patterns: ...}]` and `ignore: ["file.liquid": [Check]]`
  **crash the CLI** with `i.replace is not a function` — a minified stack trace
  instead of findings.
- `overrides:` parses as a plain object keyed by path but suppresses **nothing**.
- A broken config yields **zero output**. If `theme check` errors instead of
  summarizing, move the file aside and rerun for a real baseline before debugging.

Current entries acknowledge verified vendor findings: `sections/header.liquid` declares
42 settings against a 40 max, and `snippets/divider.liquid` gets five
`UnusedDocParam` false positives (all five params are genuinely read).

## Fonts

Self-hosted woff2 in `assets/`, emitted by `snippets/aurex-brand.liquid` as an inline
`<style>` block.

- **Never put `{{ ... | asset_url }}` inside a `.css` asset.** Liquid is not guaranteed
  to render there, `src:` stays unprocessed, every font 404s. Horizon has no such
  precedent — it ships fonts via `{{ settings.type_*_font | font_url }}` on
  `font_picker` settings. Emit `@font-face` from a `.liquid` file.
- Preload with the `preload_tag` filter, never a hand-written `<link rel="preload">`,
  or Theme Check raises `AssetPreload`.
- These families are not in Shopify's font library, so they stay as `@font-face` and
  the `font_picker` settings remain the fallback stack.

## Images and CSS assets

- Assets are **theme assets**, not content. An `image_picker` setting cannot default to
  one — it only holds a Shopify-hosted image. To show a built-in image, emit it from
  Liquid: `background-image: url('{{ 'name.svg' | asset_url }}')` inside a section's
  `<style>` block. `aurex-hero` does this for its placeholder plate.
- Placeholder plates belong in the empty branch of the `image_picker`, so a real photo
  silently replaces them.
- Shopify **minifies CSS assets on serve**: `::after` arrives as `:after`. Grep served
  CSS with the minified spelling or you will conclude a rule is missing.

## Verifying the live storefront with curl

The store is password-protected, so plain `curl` returns the password page and every
assertion silently passes against the wrong HTML. Establish a session first:

```bash
cd qa/shots
curl -s -c jar.txt -b jar.txt -o /dev/null https://ab0s0p-hh.myshopify.com/password
curl -s -c jar.txt -b jar.txt -L -o home.html \
  -d 'form_type=storefront_password&password=<pw>&utf8=%E2%9C%93' \
  https://ab0s0p-hh.myshopify.com/password
curl -s -c jar.txt -b jar.txt -L -o home.html -w 'final=%{url_effective}\n' \
  https://ab0s0p-hh.myshopify.com/
```

Assert `final=/`. If it reads `/password`, you are reading the password page.

Asset URLs are **protocol-relative** (`//host/cdn/shop/t/<id>/assets/...`) with a `?v=`
cache-buster — match with a `//`-tolerant regex and prefix `https:` before fetching.

`qa/shots/` is gitignored scratch. Clean up after yourself.

## JSON in this theme is JSONC

`config/settings_data.json`, `sections/{header,footer}-group.json` and
`templates/{index,collection}.json` all contain comments, so strict JSON parsers reject
them. Read with `grep`; do not parse.

## Housekeeping

- `.gitignore` covers `qa/shots/`, `qa/venv/`, `qa/.auth/`, `*.png`, `__pycache__/`,
  `.DS_Store`.
- `horizon/locales/` intentionally holds **only** `en.default.json` and
  `en.default.schema.json`. The other 55 live in `.locale-backup/`. Do not restore
  them unless asked.
- `horizon/.aurex/` hand-rolled validators were deleted on purpose; Theme Check replaced
  them. Recoverable from `a8190bd` only if explicitly requested.
- `assets/aurex-hero-placeholder.svg` is a **temporary** stand-in. Delete its branch in
  `sections/aurex-hero.liquid` once real hero art exists.