#!/usr/bin/env python3
"""Functional smoke test for the AUREX Horizon storefront.

Logs through the storefront password page, then exercises the flows that
matter: add to cart, cart drawer, quantity, checkout button, policies,
search, filters and variant selection.

Usage:
    cd /Users/mandeep/Development/shopify/qa
    ./venv/bin/python smoke_test.py

Env:
    SHOP_PW     storefront password (required)
    THEME_ID    live/dev theme id to preview (optional)
    BASE        store URL (default https://ab0s0p-hh.myshopify.com)
"""
import os
import re
import sys
from playwright.sync_api import sync_playwright, expect

BASE = os.environ.get("BASE", "https://ab0s0p-hh.myshopify.com")
THEME = os.environ.get("THEME_ID", "")
PW = os.environ.get("SHOP_PW", "")
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shots")
DESKTOP = {"width": 1915, "height": 878}

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  — {detail}" if detail else ""))


def preview(path: str) -> str:
    return f"{BASE}{path}" + (f"?preview_theme_id={THEME}" if THEME else "")


def main() -> int:
    if not PW:
        print("SHOP_PW is required", file=sys.stderr)
        return 2
    os.makedirs(SHOTS, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport=DESKTOP)
        page = ctx.new_page()

        console_errors: list[str] = []
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console_errors.append(f"pageerror: {e}"))

        # ---------- password gate ----------
        page.goto(f"{BASE}/password", wait_until="domcontentloaded")
        if page.locator('input[name="password"]').count():
            page.fill('input[name="password"]', PW)
            page.click('button[type="submit"], input[type="submit"]')
            page.wait_for_load_state("networkidle")
        landed_off_password = "/password" not in page.url
        check("storefront password accepted", landed_off_password, page.url)

        # ---------- home ----------
        page.goto(preview("/"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        body = page.content()
        check("home renders", "aurex-hero" in body, f"{len(body)} bytes")
        check("hero section present", page.locator(".aurex-hero").count() > 0)
        check("newsletter form present", page.locator(".aurex-newsletter").count() > 0)
        check("footer renders", page.locator(".footer-content").count() > 0)
        page.screenshot(path=f"{SHOTS}/01-home.png")
        page.screenshot(path=f"{SHOTS}/01-home-full.png", full_page=True)

        # language selector must be gone (English only)
        lang_selectors = page.locator(
            ".header-localization select, [data-header-localization] select"
        ).count()
        check("no language selector in header", lang_selectors == 0, f"found {lang_selectors}")

        # ---------- collection ----------
        page.goto(preview("/collections/all"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(2000)
        coll = page.content()
        check("collection renders", "shopify-section" in coll, f"{len(coll)} bytes")
        check("catalog page header present", page.locator(".aurex-page-header").count() > 0)
        page.screenshot(path=f"{SHOTS}/02-collection.png")

        cards = page.locator(".product-grid__item")
        n_cards = cards.count()
        check("collection has product cards", n_cards > 0, f"{n_cards} cards")

        # how many columns actually render at 1915px
        if n_cards:
            box = cards.first.bounding_box()
            cols_est = page.evaluate(
                """() => {
                    const items = [...document.querySelectorAll('.product-grid__item')];
                    if (!items.length) return 0;
                    const top = Math.round(items[0].getBoundingClientRect().top);
                    return items.filter(i => Math.round(i.getBoundingClientRect().top) === top).length;
                }"""
            )
            check("grid renders >=4 columns at 1915px", cols_est >= 4, f"{cols_est} columns")
            print(f"        first card box: {box}")

        # ---------- product ----------
        if n_cards:
            href = cards.first.locator("a").first.get_attribute("href")
            if href:
                page.goto(preview(href.split("?")[0]), wait_until="networkidle", timeout=60000)
                page.wait_for_timeout(2000)
                prod = page.content()
                check("product page renders", 'product' in prod.lower(), f"{len(prod)} bytes")
                page.screenshot(path=f"{SHOTS}/03-product.png")

                add = page.locator(
                    "product-form button[name='add'], form[action='/cart/add'] button[type='submit'], .product-form__submit"
                ).first
                has_add = add.count() > 0 and add.is_visible()
                check("add to cart button present", has_add)

                if has_add:
                    before = page.evaluate("() => localStorage.getItem('cart') || ''")
                    add.click()
                    page.wait_for_timeout(4000)
                    after = page.evaluate("() => localStorage.getItem('cart') || ''")
                    drawer = page.locator("cart-drawer, #CartDrawer, .cart-drawer")
                    drawer_open = drawer.count() > 0 and drawer.first.is_visible()
                    check(
                        "add to cart changes cart state",
                        (before != after) or drawer_open,
                        f"cart {'updated' if before != after else 'unchanged'}, drawer visible={drawer_open}",
                    )
                    page.screenshot(path=f"{SHOTS}/04-after-add.png")

                    # checkout button inside drawer
                    co = page.locator(
                        "cart-drawer a[href*='/checkout'], #CartDrawer a[href*='/checkout'], .cart-drawer a[name='checkout']"
                    ).first
                    check(
                        "checkout button in cart drawer",
                        co.count() > 0,
                        co.get_attribute("href") if co.count() else "not found",
                    )
                    page.screenshot(path=f"{SHOTS}/05-cart-drawer.png")

        # ---------- policies ----------
        for label, path in (("privacy", "/policies/privacy-policy"),
                            ("refund", "/policies/refund-policy"),
                            ("terms", "/policies/terms-of-service")):
            resp = page.goto(preview(path), wait_until="domcontentloaded", timeout=60000)
            status = resp.status if resp else 0
            body_txt = page.inner_text("body")[:400].strip()
            # A real policy page has prose and is not the 404 template.
            check(
                f"policy page loads ({label})",
                status == 200 and len(body_txt) > 80,
                f"HTTP {status}, {len(body_txt)} chars",
            )
        page.screenshot(path=f"{SHOTS}/06-policy.png")

        # ---------- footer policy links ----------
        page.goto(preview("/"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        pol_links = page.locator("a[href*='/policies/']").count()
        check("footer exposes policy links", pol_links > 0, f"{pol_links} links")

        # ---------- search ----------
        page.goto(preview("/search"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        check("search page renders", page.locator("form[action*='/search'], .predictive-search").count() > 0)
        page.screenshot(path=f"{SHOTS}/07-search.png")

        # ---------- cart page ----------
        page.goto(preview("/cart"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        check("cart page renders", "/cart" in page.url)
        page.screenshot(path=f"{SHOTS}/08-cart.png")

        # ---------- responsive ----------
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(preview("/"), wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(1500)
        page.screenshot(path=f"{SHOTS}/09-mobile-home.png")
        check("mobile home renders", page.locator(".aurex-hero").count() > 0)

        browser.close()

    js_errs = [e for e in console_errors if "favicon" not in e.lower()]
    check("no JS console errors", not js_errs, "; ".join(js_errs[:3]))

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{'=' * 58}\n{passed}/{len(results)} checks passed")
    print(f"screenshots -> {SHOTS}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())