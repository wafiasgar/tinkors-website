#!/usr/bin/env python3
"""Build the static tinkors.com site into docs/ (served by GitHub Pages).

Since 2026-12-19 the site is a single page: the playful home page
(home-playful-mockup.html), with the whiteboard and the Magnetic Alphabet
Learning Kit section, served as the home page. The earlier pages (home, kit,
about, the kit page in kit-product-mockup.html) and the Play games are no longer
published; they are still in the git history and their source files are left in
this folder. Links on the page to those old pages are pointed at sections of
this page when the site is built (see LINKS).

Run:  python3 build-site.py
Then commit docs/ and push; GitHub Pages republishes in a minute or two.
"""
import os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'docs')
DOMAIN = 'www.tinkors.com'
HOME = 'home-playful-mockup.html'
# old pages -> sections of the home page (kit and about -> the kit section,
# Tinkors Play and the games -> the whiteboard, the playable part of the page)
LINKS = [
    ('href="kit.html#get"', 'href="#product"'),
    ('href="kit.html"', 'href="#product"'),
    ('href="about.html"', 'href="#product"'),
] + [(f'https://www.tinkors.com/{g}', '#whiteboard')
     for g in ('play', 'tikos-workshop', 'mokis-forest', 'pips-studio', 'nubis-world')]
ASSET = re.compile(r'assets/[a-z0-9/_-]+\.(?:webp|png|jpg|svg|mp3)')


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    t = open(os.path.join(ROOT, HOME), encoding='utf-8').read()
    # links to the old site go to this page; the old pages and the Play games are gone
    for old, new in LINKS:
        t = t.replace(old, new)
    t = t.replace('href="https://www.tinkors.com/"', 'href="/"')
    # notes meant for the mockup, not for visitors
    t = re.sub(r'<meta name="claude:search"[^>]*>\n', '', t)
    t = re.sub(r'<!--\n  Design mockup:.*?-->\n', '', t, flags=re.S)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(t)

    # copy only the files the page uses
    used = sorted(set(ASSET.findall(t)))
    for a in used:
        dst = os.path.join(OUT, a)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, a), dst)

    open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN)
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Page not found | Tinkors</title>'
        '<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#fbf6ec;'
        'font-family:Nunito,system-ui,sans-serif;color:#231d3a;text-align:center;padding:24px}'
        'a{display:inline-block;margin-top:16px;padding:12px 22px;border-radius:14px;background:#231d3a;'
        'color:#fff;text-decoration:none;font-weight:800}</style>'
        '<main><h1>Oops, this page wandered off.</h1><p>Let\u2019s get you back to Tinkors.</p>'
        '<a href="/">Go to the home page</a></main></html>\n')

    print(f'built {OUT}: 1 page, {len(used)} files')


if __name__ == '__main__':
    main()
