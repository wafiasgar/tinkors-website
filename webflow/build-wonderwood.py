import re,os,hashlib,base64,json,sys
SRC='/Users/wafiasgar/Desktop/Tinkors Play'; OUT=sys.argv[1]; VER=sys.argv[2] if len(sys.argv)>2 else 'v1'
PAGES={'play.html':'play','Tinkors_Tikos_Workshop.html':'tikos-workshop','Tinkors_Alphabet_Adventure.html':'mokis-forest','Tinkors_Pips_Studio.html':'pips-studio','Tinkors_Nubis_World.html':'nubis-world'}
reset=open('/Users/wafiasgar/Desktop/Tinkors/webflow/tinkors-about-v2.css').read().split(':root{')[0]
imgs={}  # datauri -> filename
def grab(m):
    uri=m.group(0); mime=m.group(1)
    if uri not in imgs:
        raw=base64.b64decode(m.group(2)); h=hashlib.md5(raw).hexdigest()[:10]; ext={'image/webp':'webp','image/png':'png','image/jpeg':'jpg'}[mime]
        fn=f'wonderwood-{h}.{ext}'; open(os.path.join(OUT,'img',fn),'wb').write(raw); imgs[uri]=fn
    return '@@IMG:'+imgs[uri]+'@@'
manifest={}
for f,slug in PAGES.items():
    t=open(os.path.join(SRC,f),encoding='utf-8').read()
    t=re.sub(r'data:(image/(?:webp|png|jpeg));base64,([A-Za-z0-9+/=]+)',grab,t)
    title=re.search(r'<title>(.*?)</title>',t).group(1)
    head=t.split('</head>')[0]; css='\n'.join(re.findall(r'<style>(.*?)</style>',head,re.S))
    fonts=re.findall(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/[^"]+)"',head)
    body=t.split('<body>',1)[1].rsplit('</body>',1)[0]
    scripts=list(re.finditer(r'<script>(.*?)</script>',body,re.S)); assert len(scripts)==1,f
    js=scripts[0].group(1); html=body[:scripts[0].start()]+body[scripts[0].end():]
    for ff,ss in PAGES.items(): html=html.replace(ff,'/'+ss); js=js.replace(ff,'/'+ss)
    assert '.html' not in html.replace('innerHTML',''), (f,re.findall(r'[\w/]+\.html',html))
    html=html.replace('https://www.tinkors.com/','/')
    if slug=='play': html=html.replace('<a class="brand" href="#map">','<a class="brand" href="/" aria-label="Tinkors home">')
    bundle=('(function(){var c='+json.dumps(reset+'\n.w-embed:before,.w-embed:after{content:none}\n'+css)+',h='+json.dumps(html)+
            ';'+''.join('var l=document.createElement("link");l.rel="stylesheet";l.href='+json.dumps(u)+';document.head.appendChild(l);' for u in fonts)+'var s=document.createElement("style");s.textContent=c;document.head.appendChild(s);document.documentElement.lang="en";var r=document.getElementById("tk-ww");r.innerHTML=h;})();\n(function(){\n'+js+'\n})();\n')
    open(os.path.join(OUT,f'tinkors-{slug}-{VER}.js'),'w',encoding='utf-8').write(bundle)
    manifest[slug]={'title':title,'file':f'tinkors-{slug}-{VER}.js','size':len(bundle)}
json.dump({'pages':manifest,'images':sorted(set(imgs.values()))},open(os.path.join(OUT,'manifest.json'),'w'),indent=1)
print(json.dumps(manifest,indent=1)); print('images:',len(set(imgs.values())))
