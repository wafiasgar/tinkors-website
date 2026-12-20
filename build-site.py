#!/usr/bin/env python3
"""Build the static tinkors.com site into docs/ (served by GitHub Pages).

Since 2026-12-19 the site is the playful home page plus the first playable
game, Moki's Meadow (games/mokis-meadow, served at /play/; the old /mokis-meadow/
address redirects there). The home page is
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
] + [(f'https://www.tinkors.com/{g}', '/play/')
     for g in ('play', 'mokis-forest')
] + [(f'https://www.tinkors.com/{g}', '#whiteboard')
     for g in ('tikos-workshop', 'pips-studio', 'nubis-world')]
# the first playable game, Moki's Meadow, is copied whole to /play/
GAME = os.path.join(ROOT, 'games', 'mokis-meadow')
GAME_URL = 'play'
OLD_GAME_URLS = ('mokis-meadow',)  # earlier addresses that now redirect to /play/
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

    # Moki's Meadow: copy the game folder and add a way back to the home page
    g_out = os.path.join(OUT, GAME_URL)
    shutil.copytree(GAME, g_out)
    gp = os.path.join(g_out, 'index.html')
    g = open(gp, encoding='utf-8').read()
    g = re.sub(r'<meta name="claude:search"[^>]*>\n', '', g)
    g = g.replace('<title>Moki\'s Meadow</title>', '<title>Moki\'s Meadow | Tinkors</title>')
    g = re.sub(r'<link rel="icon"[^>]*>\n?', '', g)
    g = g.replace('</title>', '</title>\n<link rel="icon" type="image/png" sizes="32x32" href="/assets/brand/favicon-32.png">\n<link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">', 1)
    g = g.replace('<div class="small">Wonderwood · town 1 · first playable</div>',
                  '<div class="small">Wonderwood · town 1 · first playable</div>\n'
                  '    <a class="small" href="/" style="display:inline-block;margin-top:10px;color:inherit">← Back to tinkors.com</a>')
    open(gp, 'w', encoding='utf-8').write(g)
    n_game = sum(len(f) for _, _, f in os.walk(g_out))

    shutil.copy(os.path.join(ROOT, 'brand', 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    for old in OLD_GAME_URLS:
        os.makedirs(os.path.join(OUT, old), exist_ok=True)
        open(os.path.join(OUT, old, 'index.html'), 'w', encoding='utf-8').write(
            '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<title>Moki\'s Meadow | Tinkors</title><link rel="canonical" href="https://{DOMAIN}/{GAME_URL}/">'
            f'<meta http-equiv="refresh" content="0; url=/{GAME_URL}/">'
            f'<script>location.replace("/{GAME_URL}/"+location.search+location.hash)</script></head>'
            f'<body><p>Moki\'s Meadow has moved to <a href="/{GAME_URL}/">tinkors.com/{GAME_URL}</a>.</p></body></html>')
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

    print(f'built {OUT}: home page ({len(used)} files) + /{GAME_URL}/ ({n_game} files)')


if __name__ == '__main__':
    main()
