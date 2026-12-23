# How the site works

For anyone who works on websites and is picking this up. The [README](../README.md) covers day-to-day price changes.

## Summary

One static HTML page, no framework, no dependencies and no server code. A short Python script (standard library only) fills a template from two CSV files. Cloudflare Workers static assets serves the result. Orders happen on Instagram and Shopee, so the site has no cart, forms, accounts, cookies, analytics or database.

```
products.csv ─┐
settings.csv ─┼─ build.py ─► public/index.html + public/_headers ─► Cloudflare ─► artoffreshph.com
template.html ┘
```

## Files

| Path | Purpose |
| --- | --- |
| `products.csv` | Perfumes, sizes, prices, stock status and image names |
| `settings.csv` | Price date, headline numbers, Instagram and Shopee links |
| `template.html` | Markup, CSS and JavaScript, with `{{PLACEHOLDERS}}` for the data |
| `build.py` | Validates the data, renders the page and writes the response headers |
| `wrangler.jsonc` | Cloudflare configuration: domains, assets folder and build command |
| `public/` | What gets served. `index.html` and `_headers` are generated, so do not edit them by hand |
| `public/404.html` | Missing-page screen, edited by hand |

## Build

Run `python3 build.py`. It:

1. Validates both CSV files: required columns, known groups and statuses, whole-peso prices from 300 to 100,000, image files present, no duplicates. The order links must point to `ig.me/m/` or `shopee.ph/`. Any failure exits with a non-zero code and lists every problem by row.
2. Renders product cards and the Replica list. All CSV values are HTML-escaped.
3. Appends `?v=<content hash>` to each image and font URL.
4. Hashes the inline `<style>` and `<script>` blocks and writes the Content-Security-Policy into `public/_headers`.

To preview: `python3 build.py && python3 -m http.server -d public 8000`. That server ignores `_headers`. Use `npx wrangler dev` to test with them.

## Publishing

- A push to `main` starts Cloudflare Workers Builds, which runs `npx wrangler deploy`. Wrangler first runs `python3 build.py` (`build.command` in `wrangler.jsonc`).
- If the build fails, nothing is deployed and the previous version stays live.
- Each result appears as a check on the commit in GitHub.
- To roll back, revert the commit and push, or choose an earlier version under Deployments in Cloudflare.
- The custom domains, apex and `www`, are declared in `wrangler.jsonc`. The canonical URL is the apex.

## Front end

- **CSS:** inline in one `<style>` block, grouped by section. Colour tokens are on `:root`. Breakpoints are 900px (phone menu, two-column products) and 680px (single column, order bar).
- **Fonts:** Cormorant and Work Sans, self-hosted as WOFF2 in Latin and Latin Extended subsets. Latin Extended is needed for the ₱ sign.
- **Images:** WebP in two widths, chosen with `srcset`. Images below the fold load lazily. `share.jpg` stays JPEG for link previews.
- **JavaScript:** one small inline script with three jobs. It copies an enquiry to the clipboard when a perfume is tapped (`ig.me` links cannot prefill a message), closes the phone menu after a choice, and shows the phone order bar once the hero buttons scroll away. Links and the menu work without it.
- **Search and sharing:** title, description, canonical, Open Graph, `Store` structured data, `robots.txt` and `sitemap.xml`.

## Security

- The Content-Security-Policy defaults to `'none'`. Scripts and styles run only if their SHA-256 hash matches, and images and fonts load only from this site. **Inline `style=""` attributes, `onclick` handlers and third-party embeds are therefore blocked.** To add an embed or analytics, extend `policy` in `build.py`.
- Other headers: HSTS (180 days), `X-Frame-Options: DENY`, `nosniff`, a referrer policy and a permissions policy.
- Public preview URLs are switched off.
- This repository is public. It must never hold costs, stock lists, customer names, passwords or keys. Reviewer names are masked.

## Things to know

- Do not set long `Cache-Control` times in `_headers`. The rules also apply to 404 responses, so a file requested mid-deploy can be remembered as missing.
- Prices do not sync with Shopee. They are typed into `products.csv`.
- There are no automated tests beyond the build checks. After a visual change, check about 390px, 820px and 1360px wide, look for CSP errors in the console, and run Lighthouse.
- Before 24 December 2026, `index.html` was built locally and committed. Cloudflare now rebuilds it on each deploy, so the committed copy may lag behind the CSV files.
