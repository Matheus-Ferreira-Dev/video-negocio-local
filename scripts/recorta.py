"""Recorta produtos do fundo -> <campanha>/<slug>/rec/<nome>.png (pula o que já existe).
Uso: cd <campanha> && PYTHONUTF8=1 python recorta.py [slug] [--fino]
Lê <campanha>/recortes.json: {"<slug>": {"<nome>": ["menu/foto.jpg", null ou [x0,y0,x1,y1]]}}
Padrão isnet (~5 s por foto, basta em fundo liso ou escuro); --fino usa birefnet (~2 min por foto, para foto com tábua, papel ou lata junto)."""
import sys,json,numpy as np
from pathlib import Path
from PIL import Image,ImageFilter
from scipy import ndimage
from rembg import new_session,remove
s=new_session('birefnet-general' if '--fino' in sys.argv else 'isnet-general-use')
J=json.load(open('recortes.json',encoding='utf-8'))
for c,L in J.items():
    if [a for a in sys.argv[1:] if a[0]!='-'] and c not in sys.argv[1:]: continue
    for n,(f,b) in L.items():
        if (Path(c)/'rec'/f'{n}.png').exists(): continue
        im=Image.open(f'{c}/{f}').convert('RGB'); im=im.crop(b) if b else im
        if max(im.size)>1600: im.thumbnail((1600,1600),Image.LANCZOS)
        k=1100/max(im.size)
        if k>1: im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2))
        o=np.array(remove(im,session=s,post_process_mask=False)); a=o[...,3]
        l,q=ndimage.label(a>60)
        if q>1: m=l==1+np.bincount(l.ravel())[1:].argmax(); a=np.where(ndimage.binary_dilation(m,iterations=3),a,0)
        o[...,3]=a; ys,xs=np.where(a>12); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
        p=Path(c)/'rec'/f'{n}.png'; p.parent.mkdir(exist_ok=True); Image.fromarray(o).save(p); print(c,n,o.shape,flush=True)
