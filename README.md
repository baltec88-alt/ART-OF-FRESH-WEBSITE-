# Art of Fresh website

The site at https://artoffreshph.com. Every change saved to `main` publishes itself in about a minute.

## Change a price or a perfume

Open `products.csv`, change the row and save. Nothing else is needed.

- `price`: whole pesos, such as `6520`. Leave it empty to show "Ask for price"
- `mall_price`: only a price seen in a real mall shop for the same size. Leave empty if unsure, and recheck now and then
- `photo`: our own shop photo for the list, a file name in `public/img/shelf` (360px square, without `.webp`). Only use a photo of exactly that perfume, version and size
- `status`: `available`, `sold out` (stays on the page without a price) or `hidden` (taken off the page)
- `for`: `her`, `him`, `both` or `home`
- `type`: `tester`, `set` or empty. Sizes of 30ml and below are tagged as small sizes automatically
- `scent`: `Fresh`, `Floral`, `Fruity`, `Woody`, `Spicy`, `Sweet`, `Musky` or empty
- `image`: only for perfumes that should get a photo card
- `image`: the picture's name. A new picture needs two files in `public/img`: `name.webp` (700px wide) and `name-s.webp` (400px wide)

Two more columns are optional. `pick` can be `best` (shows under Best sellers) or `new` (shows under New releases). `shopee` can hold the perfume's own Shopee link, without anything after a `?`. If it is empty, the page links to the whole shop.

`settings.csv` holds the date shown beside the prices, the two numbers under the first photo, the Instagram and Shopee links, the payment methods and couriers (separate names with `;`, and never add account numbers), and the public contact number and email. Update `prices_as_of` whenever prices change.

If something is typed wrong, the publish stops and the version already online stays up. The Cloudflare log names the row to fix.

## Rules

- This repository is public. Never add costs, stock lists, customer names, passwords or keys.
- Never show a customer's full username. Mask it, for example `z*****h`.

## For web developers

- [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md): who hosts the site, protocols, code, build, security and testing
- [CHANGELOG.md](CHANGELOG.md): what changed, why and how
