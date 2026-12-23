# Art of Fresh website

The site at https://artoffreshph.com. Every change saved to `main` publishes itself in about a minute.

## Change a price or a perfume

Open `products.csv`, change the row and save. Nothing else is needed.

- `price`: whole pesos, such as `6520`
- `status`: `available`, `sold out` (stays on the page without a price) or `hidden` (taken off the page)
- `group`: `her`, `him` or `replica`
- `image`: the picture's name. A new picture needs two files in `public/img`: `name.webp` (700px wide) and `name-s.webp` (400px wide)

`settings.csv` holds the date shown beside the prices, the two numbers under the first photo, and the Instagram and Shopee links. Update `prices_as_of` whenever prices change.

If something is typed wrong, the publish stops and the version already online stays up. The Cloudflare log names the row to fix.

## Rules

- This repository is public. Never add costs, stock lists, customer names, passwords or keys.
- Never show a customer's full username. Mask it, for example `z*****h`.

## Files

- `template.html`: text, layout and styles
- `build.py`: checks the lists and makes `public/index.html` and `public/_headers`. Cloudflare runs it on each publish
- `wrangler.jsonc`: Cloudflare settings
