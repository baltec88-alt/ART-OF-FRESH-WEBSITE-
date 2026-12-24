# How the site works

For anyone who works on websites and is picking this up. The [README](../README.md) covers day-to-day price changes.

## Summary

Static HTML: a front page plus one page per perfume. No framework, no dependencies and no server code. A short Python script (standard library only) fills two templates from two CSV files. Cloudflare Workers static assets serves the result. Orders happen on WhatsApp, Instagram and Shopee, so the site has no cart, accounts, cookies or database.

```
products.csv ─┐
settings.csv ─┼─ build.py ─► public/index.html + public/_headers ─► Cloudflare ─► artoffreshph.com
template.html ┤          + public/p/*.html + public/sitemap.xml
perfume.html  ┘
```

## Who hosts what

| Part | Provider | Notes |
| --- | --- | --- |
| Website hosting | **Cloudflare**, Workers static assets | Project `art-of-fresh`. Served from Cloudflare's global network, so there is no origin server to maintain |
| Domain registrar | **Cloudflare Registrar** | artoffreshph.com, registered 23 December 2026 for one year |
| DNS | **Cloudflare DNS** | Apex and `www` both point to the Worker |
| Security certificate | **Cloudflare** | Issued and renewed automatically |
| Code and version history | **GitHub** | This repository, branch `main` |
| Build and deploy | **Cloudflare Workers Builds** | Its GitHub access is limited to this repository |
| Orders and payment | **WhatsApp, Instagram and Shopee** | Outside this site. No order, payment or customer data passes through it |

The shop owner holds the Cloudflare and GitHub accounts. Ask them for access. Logins are never stored here.

## Protocols

| Layer | In use |
| --- | --- |
| Web | HTTPS over HTTP/3 (QUIC), confirmed in Chrome on 24 December 2026. Browsers without HTTP/3 fall back to an earlier version |
| Encryption | TLS, with TLS 1.3 enabled |
| HTTPS enforcement | HSTS response header, 180 days |
| Compression | Automatic at Cloudflare (Zstandard seen in Chrome) |
| Deploys | Git over HTTPS to GitHub, then Wrangler to Cloudflare |

The HTTP to HTTPS redirect and the minimum TLS version are domain settings in the Cloudflare dashboard, under SSL/TLS, Edge Certificates. They are not controlled from this repository.

## Code

| Language | Where | Used for |
| --- | --- | --- |
| HTML5 | `template.html`, `public/404.html` | Page structure |
| CSS3 | `<style>` in `template.html` | Layout and look. No Tailwind, Bootstrap or preprocessor |
| JavaScript | `<script>` in `template.html` | Search, quick picks, scent finder and phone menu. No React, jQuery or npm packages |
| Python 3 | `build.py` | Build step only, standard library only. Nothing in Python runs for visitors |
| CSV | `products.csv`, `settings.csv` | Content |
| JSONC | `wrangler.jsonc` | Hosting configuration |

The code was written with Claude Code (Anthropic) at the shop owner's direction. There is no CMS such as WordPress, Wix or Shopify.

## Files

| Path | Purpose |
| --- | --- |
| `products.csv` | Every item shown: brand, size, price, stock status, who it is for, type, scent group and image name. Rows with an image also become photo cards |
| `settings.csv` | Price date, headline numbers, Instagram and Shopee links, payment methods, couriers, public mobile number and email |
| `template.html` | Front page: markup, CSS and JavaScript, with `{{PLACEHOLDERS}}` for the data |
| `perfume.html` | The page each perfume gets at `/p/<brand-name-size>` |
| `build.py` | Validates the data, renders the page and writes the response headers |
| `wrangler.jsonc` | Cloudflare configuration: domains, assets folder and build command |
| `public/` | What gets served. `index.html`, `sitemap.xml`, `_headers` and `p/` are generated, so do not edit them by hand. `p/` is not committed, because Cloudflare builds it on each deploy |
| `public/404.html` | Missing-page screen, edited by hand |

## Build

Run `python3 build.py`. It:

1. Validates both CSV files: required columns, known statuses, types and scent groups, whole-peso prices from 50 to 100,000, image files present, no duplicates. The order links must point to `ig.me/m/` or `shopee.ph/`. WhatsApp links are made from `contact_phone`. Any failure exits with a non-zero code and lists every problem by row.
2. Renders product cards, the Replica list, the full list, one page per perfume and the sitemap. All CSV values are HTML-escaped.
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
- **JavaScript:** one inline script. It runs the search, filters, quick picks and scent finder over the full list, closes the phone menu after a choice, and shows the phone order bar once the hero buttons scroll away. Without it the whole list shows and every order link still works, because the WhatsApp messages are written into the links at build time.
- **Search and sharing:** title, description, canonical, Open Graph, `Store` structured data, `Product` structured data on each perfume page, `robots.txt` and `sitemap.xml`.

## Security

- The Content-Security-Policy defaults to `'none'`. Scripts and styles run only if their SHA-256 hash matches, and images and fonts load only from this site. **Inline `style=""` attributes, `onclick` handlers and third-party embeds are therefore blocked.** The one outside script allowed is Cloudflare Web Analytics (`static.cloudflareinsights.com`), which uses no cookies and is switched on in the Cloudflare dashboard. To add anything else, extend `policy` in `build.py`.
- Other headers: HSTS (180 days), `X-Frame-Options: DENY`, `nosniff`, a referrer policy and a permissions policy.
- Public preview URLs are switched off.
- This repository is public. It must never hold costs, stock lists, customer names, passwords or keys. Reviewer names are masked.

## Things to know

- Do not set long `Cache-Control` times in `_headers`. The rules also apply to 404 responses, so a file requested mid-deploy can be remembered as missing.
- Prices do not sync with Shopee. They are typed into `products.csv`.
- There are no automated tests beyond the build checks. After a visual change, check about 390px, 820px and 1360px wide, look for CSP errors in the console, and run Lighthouse.
- Before 24 December 2026, `index.html` was built locally and committed. Cloudflare now rebuilds it on each deploy, so the committed copy may lag behind the CSV files.
