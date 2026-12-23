# Art of Fresh website

A single static page. Cloudflare serves the `public` folder, and every push to `main` publishes a new version.

- `products.csv`: perfumes, sizes, prices and image names
- `template.html`: text, layout and styles
- `build.py`: combines the two into `public/index.html`. Run `python3 build.py` after any change and commit the result.
- `public/img`: photos and logo
- `wrangler.jsonc`: Cloudflare settings

When prices change, also update `DATE` in `build.py`.
Never show a customer's full username. Mask it, for example `z*****h`.
