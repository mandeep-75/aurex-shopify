# Horizon Theme - Technical Customization Map

> Domain: `aurexindia.shop` | Theme version: 4.2.0 (Horizon)  
> This is a **read-only analysis**. All findings are based on actual files in `/Users/mandeep/Development/shopify/horizon/`.  
> **Binding reference:** `AGENTS.md` (must be honored for all changes).

---

## 1. GLOBAL DESIGN TOKENS

### 1.1 Theme settings schema (`config/settings_schema.json`)

The schema contains 18 top-level setting groups (by `name`):

1. `theme_info` — meta info only
2. `t:names.logo_and_favicon` — Logo, inverse logo, logo heights (desktop/mobile), favicon
3. `t:names.colors` — Color palette system (uses `color_palette` type)
4. `t:names.typography` — Fonts, text color, heading/body sizes/line-heights/letter-spacing/case
5. `t:names.page_layout` — Page layout widths/heights/spacing controls
6. `t:names.animations` — Motion/animation settings
7. `t:names.badges` — Badge styles/colors
8. `t:names.buttons` — Button styles, radii, borders, text case, fonts
9. `t:names.cart` — Cart styling/settings
10. `t:names.drawers` — Drawer styles (background/text/border)
11. `t:names.icons` — Icon stroke
12. `t:names.input_fields` — Input backgrounds/text/border/radius/width
13. `t:names.popovers_and_modals` — Popover/modal styles/radii/borders
14. `t:names.prices` — Price styling
15. `t:names.product_cards` — Product card appearance
16. `t:names.search` — Search UI
17. `t:names.swatches` — Variant swatch dimensions/style/border
18. `t:names.variant_pickers` — Variant picker button styles/radii/borders

**Key setting IDs (exact):**

**Logo & Favicon**
- `logo` (image_picker)
- `logo_inverse` (image_picker)
- `logo_height` (range 12-100px, default 36; visible if logo/logo_inverse set)
- `logo_height_mobile` (range 12-100px, default 28)
- `favicon` (image_picker)

**Colors**
- `color_palette` (color_palette type). Default: `{"background":"#ffffff","foreground":"#000000"}`  
  Note: the full color palette also includes many derived palette entries (primary/secondary buttons, inputs, variants, selected variants, etc.) defined as individual color settings throughout the schema (e.g. `palette_primary_button_background`, `palette_primary_button_text`, `palette_primary_button_border`, `palette_secondary_*`, `palette_input_*`, `palette_variant_*`, `palette_selected_variant_*`).

**Typography**
- `page_text_color` (color; defaults to `settings.color_palette.foreground`)
- `type_body_font` (font_picker; default `work_sans_n4`) — body
- `type_subheading_font` (font_picker; default `work_sans_n5`) — subheading
- `type_heading_font` (font_picker; default `anonymous_pro_n4`) — heading
- `type_accent_font` (font_picker; default `anonymous_pro_n4`) — accent
- Paragraph: `type_size_paragraph` (select 10/12/14/16/18, default `14`), `type_line_height_paragraph` (tight/normal/loose, default `body-normal`)
- Headings H1–H6: each has `type_font_h*` (heading/accent; H3 also has subheading/body options), `type_size_h*` (size range 10px up to 184px depending on level; H1 default `72`, H2 default `48`), `type_line_height_h*` (display-tight/normal/loose), `type_letter_spacing_h*` (heading-tight/normal/loose), `type_case_h*` (none/uppercase). (Defaults vary by level.)
- Buttons/fonts: `type_font_button_primary`, `type_font_button_secondary` (referenced in CSS)

**Layout/spacing/motion (representative IDs from schema groups):**
- Page layout: width/height related settings exist in `t:names.page_layout` group (see schema). Also section height variables are computed in CSS.
- Buttons: `button_border_radius_primary`, `button_border_radius_secondary` (px), `primary_button_border_width`, `secondary_button_border_width`, `button_text_case_primary`, `button_text_case_secondary`
- Inputs: `inputs_border_radius` (px), `input_border_width` (px)
- Pills: `pills_border_radius` (px)
- Popovers/modals: `popover_border_radius`, `popover_border_width`, `popover_border_color`, `drawer_border_color`
- Swatches/variants: `variant_swatch_width`, `variant_swatch_height`, `variant_swatch_radius`, `variant_swatch_border_width`, `variant_swatch_border_style`, `variant_swatch_border_opacity`, `variant_button_radius`, `variant_button_border_width`
- Cart: `cart_price_font`
- Icons: `icon_stroke` (thin/heavy/default)
- Badges: badge colors (e.g. `badge_sale_background_color`, `badge_sale_text_color`, `badge_sold_out_*`)
- Drawers: drawer background/text/border colors
- Popovers: popover background/text/border colors
- Quick add: `quick_add_background`, `quick_add_text`

> Note: The full schema is extensive (2119 lines). The above lists are the core merchant-controllable tokens. Treat any setting ID that appears in `config/settings_schema.json` as a public setting (preserve IDs/types/defaults if edited).

---

### 1.2 CSS custom properties from `snippets/theme-styles-variables.liquid`

Renders `@font-face` declarations via `font_face` filter for body/subheading/heading/accent (regular/bold/italic/bold-italic) with `font-display: swap`. Defines `:root` variables grouped as:

**Layout & geometry**
- Safe areas: `--safe-area-inset-top/right/bottom/left`
- Widths: `--sidebar-width: 25rem`, `--theme-drawer-width: 30rem`, `--narrow-content-width: 36rem`, `--normal-content-width: 42rem`, `--narrow-page-width: 90rem`, `--normal-page-width: 120rem`, `--wide-page-width: 150rem`
- Section heights: `--section-height-small/medium/large` (responsive via media queries 40em/60em)
- Page width tokens used by layout: `--page-content-width`, `--page-width`, `--page-margin`

**Typography**
- Font families/styles/weights (from font pickers):  
  `--font-body--family/style/weight`, `--font-subheading--family/style/weight`, `--font-heading--family/style/weight`, `--font-accent--family/style/weight`
- Margin/spacing for text: `--font-heading--spacing`, `--font-h1--spacing`..`--font-h6--spacing`, `--font-paragraph--spacing`
- Letter spacing presets: `--letter-spacing-sm`, `--letter-spacing--display-tight/normal/loose`, `--letter-spacing--heading-tight/normal/loose`, `--letter-spacing--body-tight/normal/loose`
- Line heights: `--line-height--display-tight/normal/loose`, `--line-height--heading-tight/normal/loose`, `--line-height--body-tight/normal/loose`, base `--line-height`
- Fluid font sizes via `clamp()` for `paragraph, h1,h2,h3,h4,h5,h6`: `--font-size--paragraph`, `--font-size--h1`..`--font-size--h6`
- Hardcoded sizes: `--font-size--3xs`..`--font-size--6xl`
- Menu font sizes: `--menu-font-sm/md/xl/2xl--size/line-height`
- Preset tokens: `--font-paragraph--size/family/style/case/line-height/weight`, `--font-h1--...` etc (with letter-spacing/case where applicable)

**Colors (base)**
- `--color-error: #8B0000`, `--color-success: #006400`, `--color-white`, `--color-white-rgb`, `--color-instock/#3ED660`, `--color-lowstock/#EE9441`, `--color-outofstock/#C8C8C8`

**Opacity**
- `--opacity-5/8/10/15/20/25/30/40/50/60/70/80/85/90`
- `--opacity-subdued-text: 0.8`, `--opacity-muted-text: 0.6`

**Motion**
- Easing: `--ease-out-cubic`, `--ease-out-quad`, `--animation-timing-*` (hover/active/bounce/default/fade-in/fade-out)
- Speeds: `--animation-speed-fast/medium/speed/speed-slow`, `--drawer-animation-speed`, `--animation-values`
- Spring easings/durations (e.g. `--spring-d300-b0-easing/duration`, etc.)
- View transitions: `--view-transition-old-main-content`, `--view-transition-new-main-content`

**Spacing (margin/padding/gap)**
- Margins: `--margin-3xs/2xs/xs/sm/md/lg/xl/2xl/4xl/6xl`
- Padding: `--padding-3xs/2xs/xs/sm/md/lg/xl/2xl/3xl/4xl/5xl/6xl`
- Gaps: `--gap-3xs/2xs/xs/sm/md/lg/xl/2xl/3xl`
- Scales: `--spacing-scale-md: 0.7`, `--spacing-scale-default: 1.0`
- Checkout gap: `--checkout-button-gap: 10px`

**Radii & borders**
- Radii: `--style-border-radius-xs/sm/md/50/lg`, `--style-border-radius-pills` (from setting), `--style-border-radius-inputs`, `--style-border-radius-buttons-primary/secondary`, `--style-border-radius-popover`
- Border widths: `--style-border-width`, `--style-border-width-primary/secondary/inputs`
- Border styles: `--style-border-popover`, `--style-border-drawer`
- Swatch borders: `--style-border-swatch-opacity/width/style`

**Focus, icons, inputs, buttons, drawers, modals, cards, cart**
- Focus: `--focus-outline-width`, `--focus-outline-offset`
- Icons: `--icon-size-2xs/xs/sm/md/lg`, `--icon-stroke-width` (from `settings.icon_stroke`)
- Inputs: `--input-padding*`, `--input-box-shadow*`, disabled colors, `--input-textarea-min-height`
- Checkbox: `--checkbox-size/radius/border/label-padding`
- Buttons: `--button-size-md`, `--button-size` (min-touch-target), `--button-padding-inline/block`, `--button-font-family-primary/secondary`, `--button-text-case-primary/secondary`
- Drawer: `--drawer-header-desktop-top`, `--drawer-padding`, `--drawer-height/width/max-width`
- Variant pickers: swatch/button sizing/radius/border (from settings)
- Slideshow: `--slideshow-controls-icon`, `--peek-next-slide-size`
- Utilities: `--backdrop-opacity`, `--backdrop-color-rgb`, `--minimum-touch-target: 44px`, `--disabled-opacity`, `--skeleton-opacity`
- Card: `--card-width-small`, `--height-small` (responsive), `--card-bg-hover/border-hover/border-focus`
- Modal/quick-add: `--modal-max-height`, `--quick-add-modal-height`, `--quick-add-modal-width`, `--quick-add-modal-gallery-width`
- Cart fonts: `--cart-primary-*`, `--cart-secondary-*` (from `settings.cart_price_font`)

Also renders `custom-color-quick-add` with `--quick-add-background/foreground` from settings. EOF

### 1.3 Color palette system (`snippets/color-palette.liquid`)

- Computes `palette_lightest` and `palette_darkest` by scanning all `settings.color_palette` entries with `alpha == 1` and comparing `color_brightness` (picks max brightness for lightest, min for darkest).  
- Computes effective hover/focus values for primary/secondary/variant/selected-variant buttons using `snippets/util-palette-hover-shift.liquid` (rendered). Chooses contrasting text color (`palette_darkest` or `palette_lightest`) based on hover background brightness when background is fully opaque; when background has alpha, preserves base text. Adjusts borders similarly when they match background.  
- Defines CSS variables on `:root`:
  - `--color-background` / `--color-background-rgb` (from `settings.page_background_color`)
  - `--color-foreground` / `--color-foreground-rgb` (from `settings.page_text_color`)
  - `--color-border` / `--color-border-rgb`
  - `--palette-lightest` / `--palette-lightest-rgb`, `--palette-darkest` / `--palette-darkest-rgb`
  - Renders `brightness-opacities` with background context
  - Button tokens: `--color-primary-button-text/background/border/focus-outline/hover-text/hover-background/hover-border`
  - `--color-secondary-button-text/background/border/hover-text/hover-background/hover-border`
  - Inputs: `--color-input-background/text/text-rgb/border`
  - Variants: `--color-variant-background/text/border/hover-text/hover-background/hover-border`
  - Selected variants: `--color-selected-variant-background/text/border/hover-text/hover-background/hover-border`

**Color schemes count:** The `color_palette` setting is a single palette structure (type `color_palette`) in settings; the theme computes lightest/darkest from all entries and generates numerous palette-derived CSS variables. There is no array of multiple named schemes in the visible codebase — scheme logic flows from `settings.color_palette` values and is extended via individual palette color settings.

### 1.4 Contrast override (`snippets/contrast-override.liquid`)

- Takes `background_color`, optional `text_color`, `border_color`, `section_id` (required), `skip_contrast` (bool), `preset` (`content` default or `ui`).
- If no background or alpha==0, outputs nothing (or handles text-only case).
- Smart contrast: if `text_color` not provided, checks contrast between background and `settings.page_text_color` (>= 4.5) — uses page text if OK, else falls back to brightness-based palette extreme (`var(--palette-darkest)` if bg_brightness>128 else `var(--palette-lightest)`).
- Border fallback: if `border_color` blank, `preset=='ui'` uses effective text color; otherwise uses brightness-based extreme.
- Outputs scoped CSS for `.color-custom-{{ section_id }}` (and `.color-custom-{{ section_id }} .text-block` in content preset context) setting `--color-background/rgb`, renders `brightness-opacities`, sets `--color/--color-rgb/--color-foreground/--color-foreground-rgb/--color-foreground-muted/subdued/--color-border/rgb`. Also sets form tokens on `.color-custom-{{ section_id }}` only: `--input-disabled-*`, `--checkbox-border`. Applies `color` and `background-color` to the scoped element.


---

## 2. TYPOGRAPHY

### Font loading & configuration
- Font pickers in settings: `type_body_font`, `type_subheading_font`, `type_heading_font`, `type_accent_font` (all `font_picker`).
- `snippets/theme-styles-variables.liquid` generates `@font-face` blocks for each font (regular, bold via `font_modify: 'weight','bold'`, italic via `font_modify: 'style','italic'`, bold+italic) using Liquid `font_face` filter with `font_display: 'swap'`. Dedupe via `rendered_fonts` string.
- CSS variables expose families/styles/weights and fluid sizes for presets. No custom self-hosting logic beyond Shopify font system is present; theme uses Shopify’s font picker (Google Fonts/custom fonts managed in Admin). Assets contain no custom font files (flat assets dir has CSS/JS/images only).

### Exact setting IDs for body/heading and controls
**Body (paragraph):**
- `type_body_font` (font_picker) — font family
- `type_size_paragraph` (select: 10,12,14,16,18; default 14)
- `type_line_height_paragraph` (select: body-tight/normal/loose; default body-normal)

**Headings (H1–H6):**
- H1: `type_font_h1` (heading/accent; default heading), `type_size_h1` (10..184px; default 72), `type_line_height_h1` (display-tight/normal/loose; default display-normal), `type_letter_spacing_h1` (heading-tight/normal/loose; default heading-normal), `type_case_h1` (none/uppercase; default none)
- H2: same pattern as H1 (defaults: font heading, size 48, line-height display-normal, letter-spacing heading-normal, case none)
- H3: `type_font_h3` includes heading/accent/subheading/body (default heading); sizes up to 184px (default varies), line-height display-*, letter-spacing heading-*, case none/uppercase
- H4–H6: similar controls (font selection among available roles, size, line-height, letter-spacing, case) as defined in schema.

Subheading: `type_subheading_font` (font_picker). Accent: `type_accent_font` (font_picker).

---

## 3. LAYOUT / SPACING

### Settings controlling container width/section spacing/page width
From schema (`t:names.page_layout` group present; full IDs not enumerated exhaustively in header excerpt but CSS tokens show):
- CSS defines page widths: `--narrow-page-width: 90rem`, `--normal-page-width: 120rem`, `--wide-page-width: 150rem` (1500px/1200px/900px approx at 10px base)
- Layout classes: `.page-width-wide/normal/narrow/content` set `--page-content-width` and `--page-width = content-width + 2*page-margin` (margins account for safe areas)
- Section grid uses `--full-page-grid-central-column-width` derived from `--page-width`/margins
- Spacing scale defined as CSS variables (margins/padding/gaps 3xs→6xl). Section padding controlled per section via block/section spacing settings (many sections use `padding-block-start/end` and `spacing-style` rendering).

**Container/section width control:** Sections typically expose `section_width` setting (select page-width/full-width) — e.g. footer: `section_width` (page/full, default page). Header rows use `section_width` in classes. Hero/footer sections show `section_width` in their schema blocks.

**Section spacing:** Sections use `spacing-style` (rendered via `snippets/spacing-style.liquid` conceptually) and per-section padding settings like `padding-block-start`, `padding-block-end`, `gap` ranges.

### Global spacing rhythm
Defined in `assets/base.css` and `snippets/theme-styles-variables.liquid`:
- Spacing tokens: margins/paddings/gaps from 3xs (0.125rem) up to 6xl (5rem) in variables.
- Also scale factors `--spacing-scale-md/default`.
- Base rhythm influenced by line-heights and text presets.

---

## 4. HEADER

### Source files
- `sections/header.liquid` (main header component, schema embedded)
- `sections/header-group.json` (group config)
- `sections/header-announcements.liquid`
- Snippets: `snippets/header-row.liquid`, `snippets/header-actions.liquid`, `snippets/theme-drawer.liquid`, `snippets/theme-drawer-header.liquid`, `snippets/theme-drawer-styles.liquid`
- JS: `assets/header.js`, `assets/header-drawer.js`, `assets/header-actions.js`, `assets/header-menu.js`

### Key merchant settings (from `sections/header.liquid` schema — embedded; representative)
Header section schema (referenced in file) exposes settings including:
- Sticky behavior: `enable_sticky_header` (values like `always`, `scroll-up`, or none by default logic) — handled as `sticky = 'always' | 'scroll-up'`
- Transparent header: `enable_transparent_header_home` (bool), `enable_transparent_header_product`, `enable_transparent_header_collection`, plus `text_color_transparent_home/product/collection`
- Layout/rows: `menu_row` (top/bottom), `search_row` (top/bottom), `localization_row` (top/bottom), `localization_position` (left/right)
- Search: `show_search` (bool) → sets `search_style = 'modal'` when true
- Icons/actions: `actions_display_style` (text/icon or variants), `actions_font`, `actions_font_size`, `actions_text_case`, `customer_account_menu` (setting)
- Logo options: logo is rendered via block `_header-logo` (`content_for 'block', type: '_header-logo', id: 'header-logo'`) — logo images come from global settings (`settings.logo`, `settings.logo_inverse`) and logo heights from `settings.logo_height`/`logo_height_mobile`
- Menu layout: rendered via block `_header-menu` (desktop variant `header-menu`, mobile variant passed as `variant: 'mobile'`, and `variant: 'navigation_bar'` when present)
- Announcement bar: `header-announcements.liquid` section exists (separate)
- Transparency: computed based on page template + settings; sets `transparent` flag and text contrast colors
- Bubble/cart icon styling: `bubble_style` (custom/default) with `bubble_background_color`, `bubble_text_color` overrides; bubble colors adapt to row colors

### Rendering & JS components
- Main element: `<header-component id="header-component" ...>` custom element (class `header`)
- Renders up to 2 rows (`top,bottom`) based on blocks placement; optional navigation bar row when menu variant `navigation_bar` present
- Localization: renders dropdown/localization form; shows language/country based on `show_language/show_country` and available counts
- Drawer: uses theme drawer system (`snippets/theme-drawer.liquid`, `assets/header-drawer.js`); mobile menu rendered via drawer_menu capture
- Search: rendered as modal style when enabled (`snippets/search.liquid`)
- JS assets: `header.js` (module), `header-drawer.js`, `header-actions.js`, `header-menu.js` register/drive interactions (component framework elements)

---

## 5. FOOTER

### Source files
- `sections/footer.liquid` — main footer section (grid of blocks, schema allows many block types)
- `sections/footer-utilities.liquid` — policies/links/utilities area (max 3 blocks)
- `sections/footer-group.json` — auto-generated group containing footer section(s)

### Settings & blocks (footer.liquid)
Settings:
- `section_width` (page-width/full-width, default page-width)
- `gap` (range 0-100px, default 0)
- `background_color` (color; defaults to `settings.color_palette.foreground`) — passed to `contrast-override` with section_id
- Padding: `padding-block-start` (default 20), `padding-block-end` (default 20)

Blocks accepted (from schema): `_divider`, `@app`, `button`, `follow-on-shop`, `group`, `icon`, `image`, `menu`, `payment-icons`, `text`, `logo`, `jumbo-text`, `social-links`, `email-signup`

Grid logic:
- Responsive grid: 1 col mobile, up to 4 cols desktop (based on total blocks, capped at 4). Tablet 2 cols when >=4 blocks in that layout. Handles isolated last row item cases.

### Footer utilities
- Settings: `section_width`, `gap` (default 24), `background_color` (defaults to foreground), `divider_thickness` (0-5px, default 1), `divider_color` (conditional), padding block start/end (20)
- Blocks (max 3): `footer-copyright`, `footer-policy-list`, `social-links`
- CSS grid layout adapts to number of blocks (1/2/3)

---

## 6. HOMEPAGE COMPOSITION

### `templates/index.json` (homepage)
Sections present:
1. `hero_jVaWmY` — type `hero`
   - Blocks: `text_YLPk4p` (type `text`, name "t:names.heading") with text "Browse our latest products", text_color from palette background, type preset h2; `button_H9gpTf` (type `button`, name "t:names.button") label "Shop all" linking to `shopify://collections/all`, custom style with transparent background and border/text using palette background
   - Settings: media types (image/image), content direction column, horizontal alignment space-between, vertical alignment flex-end, section_width page-width, section_height medium, overlay enabled (dark), padding

2. `product_list_fa6P9H` — type `product-list`
   - Static blocks:
     - `_product-list-content` (static, name header): layout row, space-between, blocks include `_product-list-text` (renders `{{ closest.collection.title }}` as h3) and `_product-list-button` (View all, link style)
     - `_product-card` (static, name product_card): product card gap 4, contains `_product-card-gallery` (image ratio adapt) and `product-title` (rte, h6-like preset) and `price`
   - Settings include collection reference, layout, card sizing, spacing as defined in section schema (inherited from product-list section)

### `templates/product.json`
Sections:
- `main` — type `product-information` (main product page)
- `product_recommendations_qggXJq` — type `product-recommendations`

### `templates/collection.json`
Sections:
- `section` — type `section` (wrapper/structure)
- `main` — type `main-collection` (collection grid/list)

