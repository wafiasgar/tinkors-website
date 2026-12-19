"""Add Moki's letter/word lines to Play/voice/lines.json (idempotent).
Each line: file, text (what the page speaks = map key), say (what to record, if different), kind."""
import json, os, re
V = '/Users/wafiasgar/Desktop/Tinkors Play/voice'
P = os.path.join(V, 'lines.json')
d = json.load(open(P))
have = {l['file'] for l in d['lines']}
ABC = [chr(c) for c in range(65, 91)]
UP = ['B','D','P','R','M','N','W','E','F','L','O','Q','C','G']
LO = ['b','d','p','q','m','n','h','i','l','j','a','o','e']
spoken = lambda c: 'ay' if c.lower() == 'a' else c       # stop "a" being read as "uh"
CVC = ['CAT','DOG','SUN','PIG','BUS','HAT','CUP','FOX','PEN','BED','BAT','BUG','HEN','NUT','VAN','WEB','BOX','TEN','RAT','JET','MAP']
FOUR = ['FROG','DUCK','STAR','DRUM','TENT','CRAB','BELL']
SOUNDS = {'S':['sun','sock','snake','star'],'M':['moon','mouse','milk','monkey'],'B':['ball','bee','bus','banana'],'F':['fish','fox','frog','fork'],
          'D':['dog','duck','drum','door'],'P':['pig','pear','pen','pizza'],'T':['tree','tiger','train','tent'],'H':['hat','horse','house','heart']}
STORIES = [('Moki sees a bright ___ in the sky.','SUN'),('Tiko wears a ___ on his head.','HAT'),('A little ___ buzzes by the flower.','BEE'),
  ('Moki drinks water from a ___.','CUP'),('A friendly ___ says woof!','DOG'),('Pip draws a picture with a ___.','PEN'),('Nubi naps in a cosy ___.','BED'),
  ('The green ___ hops onto a lily pad.','FROG'),('Moki packs a toy in a ___.','BOX'),('The ___ says cluck, cluck!','HEN'),('Moki bangs on a big ___. Boom!','DRUM')]
new = []
def add(f, text, kind, say=None):
    e = {'file': f, 'text': text, 'kind': kind}
    if say and say != text: e['say'] = say
    new.append(e)
# 1. opening prompts
for c in UP: add(f'mh-up-{c}.mp3', f'Find every letter {c} in the forest! {c}.', 'moki-prompt')
for c in LO: add(f'mh-lo-{c}.mp3', f'Find every little {c} in the forest! little {c}.', 'moki-prompt',
                 f'Find every little {spoken(c)} in the forest! Little {spoken(c)}.')
for w in CVC + FOUR: add(f'mb-{w.lower()}.mp3', f'Build the word {w.lower()}. {w.lower()}.', 'moki-prompt')
keys = list(SOUNDS)
for a in keys:
    for b in keys:
        if a != b: add(f'ms-{a}-{b}.mp3', f'Which pictures start with {a} and which start with {b}?', 'moki-prompt')
for i, (s, w) in enumerate(STORIES, 1):
    blank = s.replace('___', 'blank')
    add(f'mst-{i:02d}.mp3', blank, 'moki-prompt')
# 2. words (tap a picture, cheers, missing-letter prompt)
words = sorted({w.lower() for w in CVC + FOUR} | {w for v in SOUNDS.values() for w in v})
for w in words: add(f'mw-{w}.mp3', w, 'moki-word', w.capitalize() + '.')
# 3. letters (tiles and "Hear the letter")
for c in ABC: add(f'mt-up-{c}.mp3', c, 'moki-letter', spoken(c).capitalize() + '.')
for c in ABC: add(f'mt-lo-{c.lower()}.mp3', 'little ' + c.lower(), 'moki-letter', f'Little {spoken(c.lower())}.')
for c in UP: add(f'ml-{c}.mp3', 'letter ' + c, 'moki-letter', f'Letter {spoken(c)}.')
# 4. story cheers (said after "Wonderful!" / "You worked it out!")
for i, (s, w) in enumerate(STORIES, 1):
    full = s.replace('___', w.lower()).split(' Boom!')[0]
    add(f'msf-{i:02d}.mp3', full, 'moki-cheer')
add('m-boom.mp3', 'Boom!', 'moki-cheer')

norm = lambda t: re.sub(r'[.!?]+$', '', re.sub(r'\s+', ' ', t.replace('’', "'")).strip().lower())
seen = {norm(l['text']): l['file'] for l in d['lines']}
added = 0
for e in new:
    k = norm(e['text'])
    if e['file'] in have: continue
    if k in seen: print('SKIP dup', e['file'], '=', seen[k]); continue
    seen[k] = e['file']; d['lines'].append(e); added += 1
json.dump(d, open(P, 'w'), indent=1, ensure_ascii=False)
print('added', added, 'total', len(d['lines']))
from collections import Counter
print(Counter(l.get('kind') for l in d['lines'] if l['file'].startswith('m')))
