# Aurex India — Horizon Theme Customization Research

**Theme:** Horizon (live, id `159407341723`) at `/Users/mandeep/Development/shopify/horizon`
**Target domain:** `aurexindia.shop`
**Goal:** Cool + unique visual identity. Zero functional regression.

This file is a running research log. Each section was read from actual theme source.
Nothing here is guessed — if something was not found, it says so.

---

## 1. Global theme settings (`config/settings_schema.json`, 2119 lines)

21 groups. The settings that matter for a visual rebrand are all **settings-only** —
no code required. Full list of setting ids below.

### 1.1 Logo & favicon — group `t:names.logo_and_favicon`
| id | type | default |
|---|---|---|
| `logo` | image_picker | — |
| `logo_inverse` | image_picker | — |
| `logo_height` | range | 36 |
| `logo_height_mobile` | range | 28 |
| `favicon` | image_picker | — |

`logo_inverse` exists → the theme already supports a light-on-dark header variant.

### 1.2 Colors — group `t:names.colors`
| id | type | default |
|---|---|---|
| `color_palette` | **color_palette** | `{"background":"#ffffff","foreground":"#000000"}` |
| `page_text_color` | color | `{{ settings.color_palette.foreground }}` |
| `page_background_color` | color | `{{ settings.color_palette.background }}` |

Only **one** global palette (`color_palette`). Section-level schemes live inside
sections, not here.

### 1.3 Typography — group `t:names.typography` (49 settings)

Four font slots, all `font_picker` (Shopify font library):
| id | default |
|---|---|
| `type_body_font` | `work_sans_n4` |
| `type_subheading_font` | `work_sans_n5` |
| `type_heading_font` | `anonymous_pro_n4` |
| `type_accent_font` | `anonymous_pro_n4` |

Defaults are Work Sans (body) + Anonymous Pro (headings) — generic.

Six heading levels h1–h6, each with 6 controls. Pattern: `type_font_h{N}` (select:
`heading`/`subheading`/`body`/`accent`), `type_size_h{N}` (select), `type_line_height_h{N}`,
`type_letter_spacing_h{N}`, `type_case_h{N}` (select).
Defaults: h1 = 72px, h2 = 48px, h3 = 32px, h4 = 24px, h5 = 18px, h6 = 16px; all
`case = none`.

Plus body scale: `type_size_paragraph` (14), `type_line_height_paragraph` (`body-normal`).

**This is the single highest-leverage rebrand lever** — 4 fonts + 30 style controls,
zero code, instant preview in the theme editor.

### 1.4 Page layout — group `t:names.page_layout`
| id | type | default |
|---|---|---|
| `page_width` | select | `narrow` |
| `page_transition_enabled` | checkbox | `true` |
| `transition_to_main_product` | checkbox | `true` |
| `add_to_cart_animation` | checkbox | `true` |

### 1.5 Animations — group `t:names.animations`
| id | type | default |
|---|---|---|
| `card_hover_effect` | select | `lift` |
| `badge_position` | select | `top-left` |
| `badge_corner_radius` | range | 40 |
| (badge colors) | color | palette-linked |

Also `page_transition_enabled`, `transition_to_main_product`, `add_to_cart_animation`
(live in page_layout).

### 1.6 Buttons — group `t:names.buttons`
Primary: `palette_primary_button_background` / `_text` / `_border`,
`primary_button_border_width` (0), `button_border_radius_primary` (100 = pill),
`type_font_button_primary`, `button_text_case_primary`.
Secondary: `palette_secondary_button_background` / `_text` / `_border`,
`secondary_button_border_width` (1), `button_border_radius_secondary` (100),
`type_font_button_secondary`, `button_text_case_secondary`.

Buttons are pill-shaped by default (`border_radius` 100). Squaring them off to e.g.
`0`/`4` is a strong, instant identity shift.

### 1.7 The remaining 15 groups
- **badges** — 10 settings, all palette-linked colors + `badge_text_transform`.
- **cart** — `cart_type` (select, default `page`), `auto_open_cart_drawer`,
  `show_cart_note`, `show_add_discount_code`, `show_installments`,
  `show_accelerated_checkout_buttons`, `empty_cart_button_link`, cart thumbnail border.
- **drawers** — `drawer_background_color` / `drawer_text_color` / `drawer_border_color`.
- **icons** — `icon_stroke` (select, `default`) → global icon stroke weight/thickness.
- **input_fields** — `palette_input_*`, `input_border_width` (1), `inputs_border_radius` (8),
  `type_preset`.
- **popovers_and_modals** — `palette_popover_*`, `popover_border_radius` (8),
  `popover_drop_shadow` (true), `popover_shadow_color`.
- **prices** — 4 × `currency_code_enabled_*` toggles + 1 more.
- **product_cards** — `quick_add`, `mobile_quick_add`, `show_second_image_on_hover`,
  `product_card_carousel`, `empty_state_collection`, `quick_add_background/text`.
- **search** — 5 settings (not yet read in detail).
- **swatches** — `show_variant_image`, `variant_swatch_width` (30), `_height` (30),
  `_radius` (100), `_border_style` (solid), `_border_width` (1), `_border_opacity` (10).
- **variant_pickers** — `palette_variant_*`, `palette_selected_variant_*`,
  `variant_button_border_width`, `variant_button_radius` (8),
  `variant_button_width` (`equal-width-buttons`).

### 1.9 CSS foundation
Only 3 CSS assets: `base.css` (1838 lines), `overflow-list.css`, `template-giftcard.css`.
No Tailwind. `base.css` not yet read — see §7.

### 1.10 `{% stylesheet %}` owners
~145 files contain `{% stylesheet %}` tags. Shopify stylesheet subsetting is active, so
CSS ships only for Liquid actually rendered on the page. Ownership map not yet
enumerated — see §7.

---

## 2. Design token system — `snippets/theme-styles-variables.liquid` (687 lines)

Emits one `:root { }` block of CSS custom properties. **This is the single best
override point in the whole theme**: a global token change propagates everywhere
without touching a single component file.

### 2.1 Page width
`--narrow-page-width: 90rem` · `--normal-page-width: 120rem` · `--wide-page-width: 150rem`
Driven by `settings.page_width` (default `narrow`). Hardcoded — not merchant-tunable
beyond the 3 presets.

### 2.2 Font families (all settings-driven)
```
--font-body--family/-style/--weight       ← settings.type_body_font
--font-subheading--family/-style/--weight ← settings.type_subheading_font
--font-heading--family/-style/--weight    ← settings.type_heading_font
--font-accent--family/-style/--weight     ← settings.type_accent_font
```
Each type level h1–h6 compiles to:
```
--font-hN--size / -family / -style / -weight / -case / -letter-spacing / -line-height
```
plus static presets `--font-size--3xs` (0.625rem) through `--font-size--6xl` (3.5rem).

**`--font-accent--*` is a dedicated fourth slot used sparingly** — ideal for a
distinctive wordmark / eyebrow-label / price accent. Nothing else uses it by default,
so setting it to something characterful is low-risk and high-impact.

### 2.3 Letter-spacing scale (3 tiers × 3 values)
```
--letter-spacing--display-{tight:-0.03em | normal:0em | loose:0.03em}
--letter-spacing--heading-{tight:-0.03em | normal:0em | loose:0.03em}
--letter-spacing--body-{tight:-0.03em | normal:0em | loose:0.03em}
```
Letter-spacing is **quantized to three steps** per tier. If a design needs wide
tracking on an eyebrow label, `loose` (0.03em) is the maximum available from settings —
beyond that requires custom CSS.

### 2.4 Radius tokens
Static: `--style-border-radius-xs: 0.2rem` · `-sm: 0.6rem` · `-md: 0.8rem` · `-lg: 1rem`
Settings-driven: `--style-border-radius-pills`, `-inputs`, `-buttons-primary`,
`-buttons-secondary`, `-popover` (all in `px` from merchant settings).

The theme mixes **rem** (static) and **px** (settings) radius units. Overriding these
means matching units to avoid mismatched corner weights across components.

### 2.5 Motion tokens
```
--ease-out-cubic: cubic-bezier(0.33, 1, 0.68, 1)
--ease-out-quad:  cubic-bezier(0.32, 0.72, 0, 1)
--animation-speed-fast: 0.0625s / -medium: 0.15s / -slow: 0.2s / base: 0.125s
--animation-timing-default / -hover / -active / -bounce / -fade-in / -fade-out
--spring-d300-b0 / d280-b0 / d220-b0 / d180-b0 (easing + duration pairs)
--drawer-animation-speed: 0.2s
```
Real `linear()` spring easings are already defined — motion quality is high out of the
box. Retiming these globally is a safe way to make the site feel faster/slower without
touching any JS.

### 2.6 Spacing
Fixed scales: `--margin-{3xs..6xl}`, `--padding-{3xs..6xl}`, `--gap-{3xs..3xl}`.
Plus two density multipliers:
```
--spacing-scale-md: 0.7
--spacing-scale-default: 1.0
```
`--margin-6xl: 5rem` and `--padding-6xl: 4rem` are the only large steps — the scale
tops out early, so generous editorial whitespace needs custom values or
`snippets/section.liquid` section padding settings.

### 2.7 Focus, icons, checkbox
```
--focus-outline-width: 0.09375rem   --focus-outline-offset: 0.2em
--icon-stroke-width: 1px | 1.5px | 2px   ← from settings.icon_stroke (thin|default|heavy)
--checkbox-size: 22px→16px desktop    --checkbox-border-radius: 7px→5px
```
`--icon-stroke-width` is a **global icon weight control**. Switching to `heavy` (2px)
is a fast way to make the whole store's iconography feel more confident/graphic.

---

## 3. Color system — `snippets/color-palette.liquid` (238 lines)

### 3.1 How many palettes
`settings.color_palette` is a single global `color_palette` type — an **array** of
named colors. Default `{"background":"#ffffff","foreground":"#000000"}`.

The snippet iterates the array and computes `--palette-lightest` / `--palette-darkest`
by `color_brightness`, **ignoring any color with alpha < 1** (line 13). Consequence:
transparent palette entries do not participate in auto-contrast.

→ **A third palette color (e.g. a brand accent) is available and will participate in
smart contrast automatically.** This is the zero-code path to adding a brand color.

### 3.2 Emitted variables
```
--color-background / -rgb          ← settings.page_background_color
--color-foreground / -rgb          ← settings.page_text_color
--color-border / -rgb              ← page_text_color (border = text color by default)
--palette-lightest / -darkest (+ -rgb)
--color-foreground-muted           ← rgb(--color-rgb, --color-foreground-rgb) / 0.6
--color-foreground-subdued         ← / 0.8
```
Plus per-component triples for: primary button, secondary button, input, variant,
selected variant — each with `-text` / `-background` / `-border` **and** a computed
`-hover-` variant.

### 3.3 Smart-contrast is automatic — important consequence
For primary button, secondary button, variant, and selected-variant, the snippet
computes hover backgrounds via `render 'util-palette-hover-shift'` then picks
`palette_darkest` or `palette_lightest` as hover text by brightness > 128.

**Implication:** you cannot set a hover text color that breaks contrast — the theme
will override it. To get a *specific* branded hover color you must either accept the
auto-shift, or override `--color-*-hover-*` in custom CSS after this snippet renders.

### 3.4 Shadows
```
--shadow-button: 0 2px 3px rgb(0 0 0 / 20%)
--shadow-drawer / --shadow-popover: 0px 4px 20px rgb(<shadow_color> / 0.15)   ← conditional
--gradient-image-overlay: linear-gradient(to top, rgb(0 0 0 / 0.5), transparent)
```
Shadows are shallow and restrained. `--shadow-button` is hardcoded — a "flat / no
shadow" or "more depth" look both require custom CSS.

Note `settings.drawer_drop_shadow` is referenced at line 225 but was **not** in the
`settings_schema.json` settings list I extracted — it is likely a section setting, not
a global one. Worth confirming before relying on it.

### 3.5 Scoped overrides — `snippets/contrast-override.liquid` (198 lines)
Provides `section_id`-scoped contrast recalculation with a matching
`color-custom-<id>` class, and a `content` | `ui` preset contract. This is the
**sanctioned** way to give an individual section its own background/foreground pair
without breaking hover/disabled states. Relevant if any hero/section needs a dark
treatment over the light page.

---

## 4. CURRENT SAVED STATE — `config/settings_data.json` (the real baseline)

The theme has **already been partially customised** away from schema defaults. Any plan
must start from these values, not the schema defaults.

### 4.1 Palette — 100% greyscale, zero brand color
```json
{"background":"#ffffff","foreground":"#000000","color1":"#333333","color2":"#DFDFDF"}
```
`color1` / `color2` **are** defined and populated (good — dividers and input borders
resolve properly). But there is no brand hue anywhere in the entire theme.

### 4.2 Fonts — all four slots are Inter
```
type_body_font      = inter_n4
type_subheading_font = inter_n5
type_heading_font    = inter_n7
type_accent_font     = inter_n7
```
One family at three weights. Clean and safe, but not distinctive — no display/serif
contrast anywhere. **The single biggest missed opportunity for "unique".**

### 4.3 Type scale — already tightened from defaults
| level | size | line-height | case |
|---|---|---|---|
| h1 | 56 | `display-tight` | none |
| h2 | 48 | `display-tight` | none |
| h3 | 32 | `display-normal` | none |
| h4 | 24 | `display-tight` | none |
| h5 | 14 | `display-loose` | none |
| h6 | 12 | `display-loose` | none |
| paragraph | 14 | `body-loose` | — |

Note the **h1→h2 gap is only 8px** (56 vs 48), while h2→h3 is 16px. On a homepage
that leads to weak hierarchy between the two largest levels.

All `type_case_*` are `none` — no uppercase usage anywhere in the theme.

### 4.4 Radii — mixed, deliberately non-uniform
| element | value |
|---|---|
| primary button | 14 |
| secondary button | 14 |
| inputs | 4 |
| popover | 14 |
| cards (`card_corner_radius`) | 4 |
| product media (`product_corner_radius`) | **0** |
| badges | 100 (pill) |
| variant swatches | 32 |
| variant buttons | 14 |

Product media is square (0) while cards are 4 — a slight inconsistency. Buttons at 14
are "soft rect", not pill (schema default is 100).

### 4.5 Behaviour settings
```
page_width            = narrow      (90rem)
cart_type             = drawer      ← already a drawer, not a page
card_hover_effect     = none        ← no lift on cards
badge_position        = top-right
icon_stroke           = default     (1.5px)
show_add_discount_code= true
variant_swatch        = 34×34, r32
```
`card_hover_effect: none` means product cards have **no hover motion at all** — a big
missed opportunity for a "feels premium" feel. `lift` is the schema default.

---

## 5. Layout shell — `layout/theme.liquid`

Render order inside `<head>` (line 10–32):
```
favicon → view-transition-opt-in → meta-tags
→ stylesheets        (overflow-list.css preload, base.css preload:true)
→ card-hover-effect-styles
→ fonts
→ scripts
→ theme-styles-variables     ← all :root tokens
→ color-palette              ← all color tokens + body colors
→ content_for_header
```
**Insertion point:** a new `{% render 'aurex-overrides' %}` between `color-palette`
and `{% if request.design_mode %}` would let a brand override layer win the cascade
against every token the theme emits, without editing `theme-styles-variables.liquid`
or `color-palette.liquid`.

`<body>` classes:
```
page-width-{{ settings.page_width }}  card-hover-effect-{{ settings.card_hover_effect }}
```

Structure: `.page-wrapper` (flex column, `100dvh`) → `#header-group`
(`{% sections 'header-group' %}`) → content → `cart-drawer`, `theme-drawer`,
`search-modal`, `quick-add-modal`.

Note lines 26–30: on `min-width: 990px` the page uses an **internal scrolling
`.page-wrapper`** rather than body scroll. Fixed/sticky positioning and
`100dvh` math are therefore viewport-relative, not document-relative — a common
source of broken custom sticky headers.

A pre-paint script sets `--header-height` / `--header-group-height`, with a `60px`
fallback for the transparent-header negative-margin case.

---

## 6. Typography loading — `snippets/fonts.liquid`

Preloads **only the 4 font slots**, `fetchpriority: 'low'`, `type: 'font/woff2'`,
each guarded by `unless settings.type_*_font.system?`.

Fonts come from Shopify's font library via `font_url` (Shopify CDN). There is **no
existing self-hosted font pathway**. Dropping a `.woff2` into `assets/` would require
adding a `<link>`/CSS and bypassing the `font_picker` settings — Tier C work, and it
would forfeit the theme's font preloading.

Since 3 of the 4 slots currently point at the same family, only **2–3 unique files**
are fetched. Reducing to fewer distinct families is a real perf win.

---

## 7. Header — `sections/header.liquid` (1819 lines) + `sections/header-group.json`

### 7.1 Two-row capable
`menu_row` (`top`/`bottom`), `search_row`, `localization_row` — menu and utilities can
sit on separate rows. Combined with `logo_position` (`left`/`center`) this gives
several distinct header layouts without code.

### 7.2 Settings (schema ids)
Layout: `logo_position`, `menu_position`, `menu_row`, `section_width`, `section_height`.
Sticky: `enable_sticky_header` (select, currently `always`).
Dividers: `divider_width`, `divider_size`, `divider_color`, `border_width`,
`bottom_border_color`.
Utilities: `show_search`, `search_position`, `show_country`, `country_selector_style`,
`show_language`, `localization_font`, `localization_font_size`, `localization_position`.
Actions: `actions_display_style` (icon/text), `actions_font`, `actions_font_size`,
`actions_text_case`, `bubble_style`, `bubble_background_color`, `bubble_text_color`.
Two-tone: `background_color_top` / `text_color_top` / `background_color_bottom` /
`text_color_bottom` — supports a **split-tone header bar**.
Transparent header, per page type, each with its own inverse logo + text color:
`enable_transparent_header_home` + `home_inverse_logo` + `text_color_transparent_home`
`enable_transparent_header_product` + `product_inverse_logo` + `text_color_transparent_product`
`enable_transparent_header_collection` + `collection_inverse_logo` + `text_color_transparent_collection`

→ **The transparent-header + inverse-logo triple is a zero-code way to get a
full-bleed immersive hero.** This is the single most impactful "cool" upgrade
available and it touches no code.

### 7.3 Blocks (from `header-group.json`)
`header-announcements` (marquee, `speed`, `divider_color`, own bg) → `header`
containing two `static: true` blocks: `_header-logo` and `_header-menu`.
Static blocks mean these are structurally fixed — merchant cannot remove them.

`_header-menu` currently: `menu: main-menu`, `type_font_primary_link: body`,
`type_case_primary_link: none`, `menu_style: featured_products`,
`drawer_accordion: false`, `drawer_dividers: false`, `navigation_bar: false`.

---

## 8. Homepage — `templates/index.json` (285 lines)

Only **two sections**:

1. **`hero_jVaWmY`** (`type: hero`) — `media_type_1/2: image`, no media assigned yet,
   `section_height: medium`, `section_width: page-width`, `toggle_overlay: true`,
   `overlay_color: #12121266`, `overlay_style: solid`, `gradient_direction: to bottom`,
   padding `100px` top / `72px` bottom. Two blocks: a `text` block
   ("Browse our latest products", `h2`, body font, `fit-content`) and a `button`
   ("Shop all" → `shopify://collections/all`, transparent bg, palette-background text).
   → Still **theme-default placeholder copy**.

2. **`product_list_fa6P9H`** (`type: product-list`) — `collection: all`,
   `layout_type: grid`, `max_products: 8`, `columns: 4`, `mobile_columns: 2`,
   `columns_gap: 8`, `rows_gap: 24`, padding `48px`. Blocks: `static-header`
   (collection title + "View all" link) and `static-product-card`
   (gallery + product title + price).

**No header/footer group, no announcement bar customization beyond default, no
collection list, no brand story, no Instagram/blog/USP strip.** The homepage is
essentially untouched Horizon.

Available but unused homepage sections (all exist in `sections/`): `logo`,
`marquee`, `collection-links`, `collection-list`, `featured-product`,
`featured-blog-posts`, `media-with-content`, `layered-slideshow`, `slideshow`,
`carousel`, `divider`, `product-recommendations`, `section` (custom liquid).

---

## 9. Footer — `sections/footer-group.json`

Two sections, both overridden to a **light** background (schema default for `footer`
is `color_palette.foreground` = black; the saved value is `color_palette.background`).

- **`footer_m9NzUG`** [`footer`] — `section_width: page-width`, `gap: 20`,
  `padding-block: 30/30`. Blocks: `group_H6VpwJ` (menu columns) + `email_signup_crihX7`.
- **`footer_utilities_jLGE8U`** [`footer-utilities`] — `gap: 24`,
  `divider_thickness: 1`, `divider_color: {{ color_palette.color2 }}` (#DFDFDF),
  `padding-block: 20/48`. Blocks: `footer_copyright`, `footer_policy_list`,
  `social_links`.

Footer section settings are thin: `section_width`, `gap`, `background_color`,
`padding-block-start`, `padding-block-end`. Richer control lives in the blocks —
`group` (menus), `text`, `social-links`, `email-signup`, `payment-icons`,
`footer-copyright`, `footer-policy-list`.

---

## 10. Product & collection templates

- **`templates/product.json`** — only `main` [`product-information`] +
  `product_recommendations_qggXJq`. Uses `color_palette.color2` for dividers.
- **`templates/collection.json`** — `section` [`section`] + `main` [`main-collection`].

Both are minimal/default. Product page is where variant picker, add-to-cart,
quantity selector, sticky ATC, media gallery and recommendations all live — the
highest-traffic page and the one with the most functionality contracts.

---

## 11. Section container system

`sections/section.liquid` is the generic wrapper used by `section`-type sections:
```
.section.section--{{ section.settings.section_width }}.color-custom-{{ section_id }}
  --section-min-height: var(--section-height-{{ section.settings.section_height }});
  --section-height-offset: var(--header-group-height, 0);   ← transparent-header aware
```

`blocks/group.liquid` is the workhorse inner container block. Its settings give
per-block control of: `content_direction`, `vertical_on_mobile`,
`horizontal_alignment` (5 options), `vertical_alignment`, `align_baseline`,
`gap` (range 12), `width`/`custom_width` + mobile variants, `height`/`custom_height`,
`background_media` (none/video/image), `background_color`, `aspect_ratio`,
`toggle_overlay` + `overlay_color` + `overlay_style` (solid/gradient) +
`gradient_direction`, `border` (none/solid/dashed) + `border_width` +
`border_opacity` + `border_color` + `border_radius`, `link`, `placeholder`,
and 4 padding ranges (`padding-block-start/end`, `padding-inline-start/end`).

**Practical consequence:** almost any visual layout — bordered cards, gradient
overlays, rounded image tiles, split backgrounds — is achievable by composing
`group` blocks in the theme editor. Very little requires code.

---

## 12. CSS ownership — verified

AGENTS.md's shared-CSS-owner contract was checked against actual source; all claims hold:

| owner file | renders | occurrences |
|---|---|---|
| `snippets/product-card.liquid` | `product-card-styles` | 1 |
| `snippets/product-grid.liquid` | owns grid layout CSS | ✓ |
| `blocks/add-to-cart.liquid` | `add-to-cart-button-styles` | 1 |
| `snippets/quick-add.liquid` | `add-to-cart-button-styles` | 1 |
| `sections/product-information.liquid` | `add-to-cart-button-styles` (sticky ATC path) | 1 |
| `snippets/quick-add-modal.liquid` | `product-media-container-styles` | 1 |

`snippets/product-card.liquid` also renders `product-card-styles` in its **empty
branch**, for later results — so grid CSS is present before products load.

**Implication:** if you reuse product-card / add-to-cart / variant-picker markup in
new custom sections, you **must** also render the matching `*-styles` snippet, or the
markup ships unstyled. This is the most likely way to accidentally break the theme.

`assets/base.css` (1838 lines) holds only global foundation + a small utility layer.
Utilities present: `.flex`, `.grid`, `.gap-style`, `.relative`, `.hidden`,
`.visually-hidden`, `.text-{left,center,right}`, `.justify-*`, `.wrap-text`,
`.custom-typography`, `.custom-font-size`, `.custom-font-weight`, `.size-style`,
`.spacing-style`, `.page-width-{narrow,normal,wide}`, `.section--full-width`,
`.section--height-{small,medium,large,full-screen}`, `.sticky-content`,
`.group-block--height-{fit,fill,custom}`, `.user-select-text`.
No Tailwind.

---

## 13. Safe-change ranking

### TIER A — settings only, zero code, zero risk
All via theme editor → Theme settings / section settings.
- 4 font slots + 30 type-scale controls (`type_*_font*`)
- Palette: add a brand hue to `color_palette` (background/foreground/color1/color2)
- All button, input, popover, badge, swatch, variant, drawer, icon-stroke settings
- `page_width`, `card_hover_effect`, `badge_position`
- Header: `enable_sticky_header`, `logo_position`, `menu_row`, `actions_display_style`,
  `enable_transparent_header_*` + inverse logos
- Homepage: add/reorder/reconfigure sections, all `group` block styling,
  per-section `padding-block-*`

### TIER B — low-risk file edits
- **`assets/aurex.css`** (new) — brand tokens, overrides, small utilities.
  Must be registered in `snippets/stylesheets.liquid`.
- Overriding `--radius-*`, `--shadow-*`, `--animation-speed*`, `--font-*` in one place.
- `locales/en.default.json` — interface strings only.
- Changing default placeholder copy in `templates/index.json`.

Risks: stylesheet subsetting means `{% stylesheet %}` inside Liquid is page-scoped —
`base.css` and a new `aurex.css` are loaded globally and outside that system, which
makes them the correct place for global overrides.

### TIER C — structural / higher risk
- Editing `snippets/theme-styles-variables.liquid` or `snippets/color-palette.liquid`
  directly (works, but forks the theme's token source — worse for future updates).
- Adding new sections/blocks; custom Liquid.
- Self-hosted fonts (no existing pathway; forfeits preloading).
- Any edit to product forms, variant pickers, quantity selectors, cart, predictive
  search, or the section rendering / hydration contracts.

**Recommended:** a single new `snippets/aurex-brand.liquid` + `assets/aurex.css`
rendered from `layout/theme.liquid` right after `color-palette`. All visual identity
in Tier A + B. Tier C avoided entirely unless the user asks for something the editor
genuinely cannot express.

---

## 14. DO NOT BREAK — functionality contracts

1. **Product form internals** — variant IDs, availability, quantity rules,
   accelerated checkout / Shopify Pay button semantics, checkout submit.
2. **Section rendering & hydration** — `sectionRenderer.renderSection`,
   `morphSection`, `hydrate(sectionId)`, `data-hydration-key` matching,
   `injectStylesheet: true` for fragment updates.
3. **CSS owner renders** — never strip a `render '*-styles'` without understanding who
   else depends on it (§12).
4. **Settings API compatibility** — setting ids, types, option values, block ids and
   their meanings are merchant-facing. Renaming `type_heading_font` would silently
   break every saved section that references presets.
5. **Stable generated ids** in templates (e.g. `static-header`) — merchant config
   depends on them.
6. **Accessibility** — focus rings, keyboard order, Escape/modal focus restoration,
   live-region ownership, contrast on merchant-selectable colors.
7. **RTL** — `dir="{{ request.locale.direction }}"`, logical properties only.
8. **Reduced motion** — any custom animation needs a reduced-motion fallback.
9. **JS lifecycle** — `super.connectedCallback()` / `updatedCallback()` /
   `disconnectedCallback()`, idempotent reconnects, full resource cleanup.

---