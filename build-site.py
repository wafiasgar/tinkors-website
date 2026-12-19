#!/usr/bin/env python3
"""Build the static tinkors.com site into docs/ (served by GitHub Pages).

Sources:
  - index.html, kit.html, about.html and assets/ in this folder
  - the Play games in ~/Desktop/Tinkors Play (hub + four worlds + voice clips)

Run:  python3 build-site.py
Then commit docs/ and push; GitHub Pages republishes in a minute or two.
"""
import os, re, shutil, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.expanduser('~/Desktop/Tinkors Play')
OUT = os.path.join(ROOT, 'docs')
DOMAIN = 'www.tinkors.com'

MAIN = {'index.html': '/', 'kit.html': '/kit', 'about.html': '/about'}
GAMES = {  # local file -> served file name (URL is the name without .html)
    'play.html': 'play.html',
    'Tinkors_Tikos_Workshop.html': 'tikos-workshop.html',
    'Tinkors_Alphabet_Adventure.html': 'mokis-forest.html',
    'Tinkors_Pips_Studio.html': 'pips-studio.html',
    'Tinkors_Nubis_World.html': 'nubis-world.html',
}
CDN = re.compile(r'https://cdn\.prod\.website-files\.com/[0-9a-f]+/[0-9a-f]+_(tinkors-[a-z-]+\.webp)')


def fix_main(t):
    for f, url in MAIN.items():
        t = t.replace(f'href="{f}', f'href="{url}')
    t = t.replace('https://www.tinkors.com/play', '/play')
    return t


def fix_game(t, used_imgs):
    for f, served in GAMES.items():
        t = t.replace(f, '/' + served[:-5])
    t = t.replace('https://www.tinkors.com/', '/')
    t = t.replace('"voice/', '"/voice/').replace("'voice/", "'/voice/")

    def img(m):
        used_imgs.add(m.group(0))
        return '/assets/play/' + m.group(1)
    return CDN.sub(img, t)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'),
                    ignore=shutil.ignore_patterns('.*'))
    os.makedirs(os.path.join(OUT, 'assets', 'play'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'voice'))

    for f in MAIN:
        t = open(os.path.join(ROOT, f), encoding='utf-8').read()
        open(os.path.join(OUT, f), 'w', encoding='utf-8').write(fix_main(t))

    used = set()
    for src, served in GAMES.items():
        t = open(os.path.join(PLAY, src), encoding='utf-8').read()
        open(os.path.join(OUT, served), 'w', encoding='utf-8').write(fix_game(t, used))

    # Images the games used to load from the Webflow CDN live in assets/play/
    # (already copied above); fetch any that are missing once and keep them.
    for url in sorted(used):
        name = CDN.match(url).group(1)
        keep = os.path.join(ROOT, 'assets', 'play', name)
        if not os.path.exists(keep):
            with urllib.request.urlopen(url) as r:
                data = r.read()
            open(keep, 'wb').write(data)
            shutil.copy2(keep, os.path.join(OUT, 'assets', 'play', name))

    # Voice clips (all of them: the shared voice map also lists the Kit Lab lines).
    n = 0
    for f in os.listdir(os.path.join(PLAY, 'voice')):
        if f.endswith('.mp3'):
            shutil.copy2(os.path.join(PLAY, 'voice', f), os.path.join(OUT, 'voice', f))
            n += 1

    open(os.path.join(OUT, 'CNAME'), 'w').write(DOMAIN + '\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')
    open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>Page not found | Tinkors</title>'
        '<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7c948;'
        'font-family:Nunito,system-ui,sans-serif;color:#231942;text-align:center}'
        'a{display:inline-block;margin-top:16px;padding:12px 22px;border-radius:999px;background:#231942;'
        'color:#fff;text-decoration:none;font-weight:800}</style>'
        '<main><h1>Oops, this page wandered off.</h1><p>Let\u2019s get you back to Tinkors.</p>'
        '<a href="/">Go to the home page</a></main></html>\n')

    print(f'built {OUT}: {len(MAIN)} pages, {len(GAMES)} games, {len(used)} images, {n} voice clips')


if __name__ == '__main__':
    main()
