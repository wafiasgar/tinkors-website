# Tinkors website

Source for [tinkors.com](https://www.tinkors.com).

- `home-playful-mockup.html`: the live home page (the whiteboard, the kit and the crew; it borrows layout patterns from tocaboca.com)
- `assets/`: character images (Tiko, Moki, Pip, Nubi), the logo and the kit photos
- `kit-product-mockup.html`, `index.html`, `kit.html`, `about.html`: earlier pages, no longer published
- `home-apple-mockup.html`, `home-shop-mockup.html`: earlier home page design mockups
- `webflow/`: the stylesheets and scripts hosted in Webflow for the live site, plus the Python helpers that build the Play (Wonderwood) game scripts

## Hosting

The live site is served by GitHub Pages from the `docs/` folder (custom domain www.tinkors.com, DNS at GoDaddy).
`docs/` is generated: don't edit it by hand.

1. Edit `home-playful-mockup.html` or `assets/` here. Links on it to old pages (kit, about, Tinkors Play and the games) are pointed at sections of the page during the build.
2. Run `python3 build-site.py` to rebuild `docs/`.
3. Commit and push. GitHub Pages republishes within a minute or two.

`webflow/` holds the files from when the site ran on Webflow; they are no longer used.
