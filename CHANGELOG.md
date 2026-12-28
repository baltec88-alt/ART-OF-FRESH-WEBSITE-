# Changelog

Newest first. Dates are Philippine time. Each entry gives what changed, why and how.

## 28 December 2026

**Delivery wording**
- The delivery section now says "Otherwise, buyers pay for delivery", because buyers outside Metro Manila pay for delivery on every order. Changed in `template.html`.

## 27 December 2026

**Free delivery offer**
- Free delivery on orders over ₱2,000 in Metro Manila, set by the owner. It shows under the first two buttons, in the delivery section and on every perfume page.

## 25 December 2026

**Full list**
- The page now lists every item in stock on Shopee (218 rows, from the shop's 20 December export), with search, filters for brand, person, scent and type, and sorting by price. Duplicate Shopee listings are merged, using the higher price where they differed. Stock numbers are never stored here.
- `products.csv` stays the single source for prices. `group` was replaced by `for`, `type` and `scent`.
- The list is plain HTML and the script only hides, filters and sorts it, so it works without JavaScript and is readable by search engines. It adds about 8 KB compressed.
- Scent groups are a general guide assigned by hand. Unclear ones are left empty.

**Inventory items**
- Added 194 items that are in stock but not on Shopee, from the 20 December inventory. They have no public price, so they show "Ask for price". Quantities stay out of this repository.
- The shop's own mists are listed as AOF, matching their labels.

**Lighter look**
- The owner asked for a cleaner, lighter page and approved a preview. The black background became white and warm cream, with dark text and gold kept for buttons and small details.
- The colours are variables at the top of the styles in `template.html` and `perfume.html`: `--bg`, `--wash`, `--ink`, `--soft`, `--gold`, `--deep` (gold for text) and `--line`.
- The first photo is now three bottles from the featured list. The marble and old first photos were removed, and the picture shown when the link is shared was remade to match.

**Simpler wording**
- The owner asked for a simple, clean page. The notes under the prices, the full list and the payment section were removed, and the rest of the text was shortened. The facts did not change.
- The top bar and the phone order bar are now solid, because buttons showed through them while scrolling.
- `prices_as_of` was removed from `settings.csv`, because no page shows it any more.

**Easier ordering**
- Every perfume has an Order button that opens WhatsApp with its name, size and price already typed. Instagram stays as a second choice.
- Quick picks above the full list: best sellers, under ₱2,000, gift sets, for him, for her and new releases.
- Scent finder: three questions (who, scent, budget) that suggest up to six perfumes from the list.
- Every perfume has its own page at `/p/...` with product details for search engines, and the sitemap lists them all.
- Cloudflare's visit counter is allowed by the security rules. It still has to be switched on in Cloudflare.
- Two Kenneth Cole items were removed. The list is now 410 items.

**Corrections from the owner**
- Cash on delivery is Metro Manila only.
- Narciso Rodriguez For Her EDT 100ml: the Shopee price was wrong, so it was removed and then replaced with the right one.
- Buyers' photos must never show a face or a name. The three in use were checked: bottles and one hand only.

**Prices for items that said "Ask for price"**
- 191 items now show a price set by the owner, and one set is marked sold out. The rest still say "Ask for price" while the owner checks them.
- All AOF mists are ₱399, set by the owner.
- The lowest price the build accepts went from 300 to 50 pesos, because small vials and mists cost less than 300.
- The owner lowered 10 prices, so they can differ from Shopee until the shop there is updated. The notes beside the prices now say so.

**Our own photos in the full list**
- `photo` in `products.csv` points to a 360px square WebP in `public/img/shelf`, cropped from Art of Fresh's product shoot with all photo metadata removed. The build stops if the file is missing.
- Photos were matched by reading the label. Where the version or size on the label differs from the list, the photo was left out.
- Items with a photo come first. "Brand, A to Z" is now a sort option. Pictures load only when scrolled into view.

**Mall prices and buyer photos**
- `mall_price` shows a crossed-out mall price beside ours. Sources, same product and size: Rustan's (Chloé Signature 75ml, Clinique Happy 100ml, Coach for Men 100ml, Cool Water 125ml, Replica 100ml and 30ml) and Look At Me (Lanvin Éclat d'Arpège 100ml). Items without a confirmed match have none. The build rejects a mall price that isn't above ours.
- Three reviews now carry the buyer's own photo from Shopee, cropped to the bottle, with usernames masked.

**Answers for buyers**
- Added cash on delivery (Metro Manila only), why prices are below the mall, and testers and small sizes.

**Scent lines**
- Each perfume card now shows its main notes, from the `description` column in `products.csv`. Other shops in the Philippines let buyers browse by scent, and this page did not say what the perfumes smell like.
- Notes were taken from Sephora, Clinique, Parfumo, Lookfantastic, Perfume Studio MNL, Oz Hair and Beauty, and Wikipedia.

## 24 December 2026

**Payment, delivery and returns**
- Added a section after "Two ways to order" covering payment methods, couriers, delivery cost, returns and the batch-code check, so buyers know before they message.
- Both lists live in `settings.csv`, separated by semicolons. The build refuses anything that looks like an account or phone number.

**Trust details**
- Added an "About Art of Fresh" section with the shop's story, mobile number, email and Instagram chat. The number and email come from `settings.csv`, are checked by the build, and also feed the structured data.
- Added same-day delivery in Metro Manila, same-day shipping nationwide, and 7-day returns for damaged items.
- Added three more five-star Shopee reviews, with usernames masked. The 10,000+ and 400+ figures were checked against the shop's own pinned post.
- Added the company name and SEC registration number, checked against the certificate. The certificate itself stays out of this public repository because it holds personal details.
- The story says "five years ago" (written December 2026), so update it as time passes.

**Look**
- Product tiles became framed cards with the price and an "Ask us" cue, so it is clear they can be tapped.
- "below SRP" is set in gold italic, order steps are in numbered panels, and reviews sit on cream cards for easier reading.
- Phones gained a menu (`<details>`, no JavaScript needed to open it) and an order bar pinned to the bottom (`IntersectionObserver`). Phones had no section navigation before.

**Easier to update**
- Prices, stock status and links moved to `products.csv` and `settings.csv`. New statuses: `sold out` and `hidden`.
- Cloudflare now runs `build.py` on each deploy, so editing a CSV file is enough.
- The build validates the data and stops the deploy on a mistake.

**Security**
- Added a hash-based Content-Security-Policy, HSTS, framing protection and a permissions policy, generated by `build.py`.
- Order links are restricted to Instagram and Shopee addresses.
- Turned off public preview URLs.
- Scanned the files and full history for keys, personal data and image metadata. Nothing was found.

**Documentation**
- Added this file and `docs/HOW-IT-WORKS.md`.

## 23 December 2026

- First version: static page from a template and a product list, hosted on Cloudflare Workers and deployed from GitHub.
- Moved to artoffreshph.com, with `www`, canonical and share-image URLs updated.
- Added the search title, structured data, sitemap, `robots.txt` and a 404 page.
- Tapping a perfume copies an enquiry for the Instagram chat.
- Converted images to WebP in two sizes and self-hosted the fonts. Page weight fell from about 900 KB to 360 KB.
- Fixed: a one-day cache rule on images also cached 404 responses during a deploy. Removed the rule and versioned asset URLs instead.
