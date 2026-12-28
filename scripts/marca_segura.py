"""python scripts/marca_segura.py entrada.mp4 saida.mp4 [t_teste ...]  (saida sem som)
Marca segura: o nome (variavel MARCA_DAGUA) espalhado na tela toda, andando na diagonal; dentro das letras a imagem e' trocada por copia borrada e clareada."""
import os,sys,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
E,S=sys.argv[1:3];TT=sys.argv[3:]
W,H,D=1080,1920,900;w,h=W+D,H+D;q=int((w*w+h*h)**.5)+20
MARCA=os.environ.get('MARCA_DAGUA','SUA MARCA');Path('fonte').mkdir(exist_ok=True)
FT=os.environ.get('FONTE_MARCA') or next((p for p in ('C:/Windows/Fonts/arialbd.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if Path(p).exists()),None)
if not FT:sys.exit('defina FONTE_MARCA com o caminho de uma fonte .ttf')
f=ImageFont.truetype(FT,122);g=ImageFont.truetype(FT,30)
m=Image.new('L',(q,q));d=ImageDraw.Draw(m);px=int(f.getlength(MARCA))+330;L='PRÉVIA · NÃO AUTORIZADO PARA POSTAGEM';pl=int(g.getlength(L))+420
for i,y in enumerate(range(0,q,400)):
    for x in range(-px+(i%2)*px//2,q,px):d.text((x,y),MARCA,font=f,fill=200)
    if i%2==0:
     for x in range(-pl+(i*211)%pl,q,pl):d.text((x,y+250),L,font=g,fill=150)
m=m.rotate(17,resample=Image.BICUBIC);o=(q-w)//2,(q-h)//2;m.crop((o[0],o[1],o[0]+w,o[1]+h)).save('fonte/mask.png')
G=("[0:v]format=gbrp,split[o][c];[c]scale=135:240,boxblur=3:2,scale=1080:1920:flags=bicubic,lutrgb=r='val*0.72+52':g='val*0.72+52':b='val*0.72+52',format=gbrp[v];"
"[1:v]format=gray,crop=1080:1920:x='%s':y='%s',format=gbrp[k];[o][v][k]maskedmerge,setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[s]")
def roda(ent,g,sai):subprocess.run(['ffmpeg','-v','error','-y']+ent+['-filter_complex',g,'-map','[s]','-an']+sai,check=True)
M=['-loop','1','-framerate','30','-i','fonte/mask.png']
if TT:
    for i,t in enumerate(TT):n=int(float(t)*30);roda(['-ss',t,'-i',E]+M,G%(n,n),['-frames:v','1',f'fonte/_t{i}.png'])
    a=[Image.open(f'fonte/_t{i}.png').convert('RGB').resize((432,768)) for i in range(len(TT))];b=Image.new('RGB',(432*len(a),768));[b.paste(x,(432*i,0)) for i,x in enumerate(a)];b.save('fonte/_f.jpg',quality=90)
else:
 DUR=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',E],check=True,capture_output=True,text=True).stdout.strip()
 roda(['-i',E]+M,G%('min(n,900)','min(n,900)'),['-t',DUR,'-c:v','libx264','-preset','veryfast','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',S]);print('ok',S)
