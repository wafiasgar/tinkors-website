"""Inject the ElevenLabs voice map into the Wonderwood pages.

Usage: python3 -I inject-voice.py

Reads /Users/wafiasgar/Desktop/Tinkors Play/voice/lines.json and, for every line whose
mp3 exists in voice/, maps its text to the clip. The injected block patches
speechSynthesis.speak/cancel, so any line the page speaks that has a recorded clip
plays the clip, and every other line keeps using the browser voice. Re-run after
adding clips; the block between the markers is replaced each time.
"""
import json, os, re

SRC = '/Users/wafiasgar/Desktop/Tinkors Play'
PAGES = ['play.html', 'Tinkors_Tikos_Workshop.html', 'Tinkors_Alphabet_Adventure.html',
         'Tinkors_Pips_Studio.html', 'Tinkors_Nubis_World.html', 'kit-lab-mockup.html']
START, END = '/* TK_VOICE_START */', '/* TK_VOICE_END */'


def norm(t):
    t = t.replace('’', "'").replace('‘', "'")
    # trailing . ! ? are ignored, so "cat", "cat." and "cat!" share one clip
    return re.sub(r'[.!?]+$', '', re.sub(r'\s+', ' ', t).strip().lower())


data = json.load(open(os.path.join(SRC, 'voice', 'lines.json')))
vmap = {norm(l['text']): 'voice/' + l['file'] for l in data['lines']
        if os.path.exists(os.path.join(SRC, 'voice', l['file']))}

# A whole line plays its clip. Otherwise the line is split into sentences, and it
# plays as a sequence of clips only if EVERY sentence has one, so voices never mix
# inside one line. Anything else falls back to the browser voice.
JS = r"""if(!('speechSynthesis' in window))return;var ss=window.speechSynthesis,sp=ss.speak.bind(ss),cn=ss.cancel.bind(ss),q=[],a=null,tok=0;
function n(t){return String(t||'').replace(/[‘’]/g,"'").replace(/\s+/g,' ').trim().toLowerCase().replace(/[.!?]+$/,'')}
function list(t){var w=V[n(t)];if(w)return [w];var parts=String(t||'').replace(/([.!?])\s+/g,'$1\u0001').split('\u0001'),out=[];if(parts.length<2)return null;for(var i=0;i<parts.length;i++){if(!n(parts[i]))continue;var c=V[n(parts[i])];if(!c)return null;out.push(c)}return out.length?out:null}
function stop(){tok++;q=[];if(a){try{a.pause()}catch(e){}a=null}}
function next(my,u,first){if(my!==tok)return;var s=q.shift();if(!s){a=null;return}a=new Audio(s);a.onended=function(){next(my,u,false)};a.onerror=function(){next(my,u,false)};a.play().catch(function(){if(my!==tok)return;if(first){stop();sp(u)}else next(my,u,false)})}
ss.speak=function(u){var l=list(u&&u.text);if(!l)return sp(u);stop();cn();q=l.slice();next(tok,u,true)};
ss.cancel=function(){stop();return cn()};"""

block = (START + "\n(function(){var V=" + json.dumps(vmap, ensure_ascii=False) + ";\n" + JS + "\n})();\n" + END + "\n")

for f in PAGES:
    p = os.path.join(SRC, f)
    s = open(p, encoding='utf-8').read()
    if START in s:
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n?', lambda m: block, s, flags=re.S)
    else:
        m = re.search(r'<script>', s[s.find('<body'):])
        i = s.find('<body') + m.end()
        s = s[:i] + '\n' + block + s[i:]
    open(p, 'w', encoding='utf-8').write(s)
    print('voice map', len(vmap), 'clips ->', f)
