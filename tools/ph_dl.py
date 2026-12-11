
import json,urllib.request,os,sys
op=urllib.request.build_opener(); op.addheaders=[('User-Agent','splice-asset-fetch/1.0')]; urllib.request.install_opener(op)
AS=sys.argv[1]; names=sys.argv[2:]
for m in names:
    j=json.load(urllib.request.urlopen('https://api.polyhaven.com/files/'+m))
    if 'gltf' in j: g=j['gltf'].get('1k',{}).get('gltf'); kind='m'
    else: g=None; kind='t'
    d=os.path.join(AS,m); os.makedirs(d,exist_ok=True)
    if g:
        urllib.request.urlretrieve(g['url'],os.path.join(d,os.path.basename(g['url'])))
        for rel,inc in g.get('include',{}).items():
            p=os.path.join(d,rel); os.makedirs(os.path.dirname(p),exist_ok=True); urllib.request.urlretrieve(inc['url'],p)
    else:
        for mp in ['Diffuse','nor_gl','Rough','AO','Displacement','arm']:
            f=j.get(mp,{}).get('2k',{}).get('jpg')
            if f: urllib.request.urlretrieve(f['url'],os.path.join(d,mp+'.jpg'))
    print('ok',m,kind)
