# Tinkors website

Source for [tinkors.com](https://www.tinkors.com).

- `index.html`, `kit.html`, `about.html`: the main site pages (open them directly in a browser)
- `assets/`: character images (Tiko, Moki, Pip, Nubi)
- `home-apple-mockup.html`, `home-shop-mockup.html`: home page design mockups
- `webflow/`: the stylesheets and scripts hosted in Webflow for the live site, plus the Python helpers that build the Play (Wonderwood) game scripts

## Hosting

The live site is served by GitHub Pages from the `docs/` folder (custom domain www.tinkors.com, DNS at GoDaddy).
`docs/` is generated: don't edit it by hand.

1. Edit `index.html`, `kit.html`, `about.html` or `assets/` here, or the games in `~/Desktop/Tinkors Play`.
2. Run `python3 build-site.py` to rebuild `docs/`.
3. Commit and push. GitHub Pages republishes within a minute or two.

`webflow/` holds the files from when the site ran on Webflow; they are no longer used.
