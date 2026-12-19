# Tinkors website

Source for [tinkors.com](https://www.tinkors.com).

- `index.html`, `kit.html`, `about.html`: the main site pages (open them directly in a browser)
- `assets/`: character images (Tiko, Moki, Pip, Nubi)
- `home-apple-mockup.html`, `home-shop-mockup.html`: home page design mockups
- `webflow/`: the stylesheets and scripts hosted in Webflow for the live site, plus the Python helpers that build the Play (Wonderwood) game scripts

The live site runs on Webflow. To change it, update the matching file in `webflow/`, upload it as a new versioned asset, point the page embed at it and republish.
