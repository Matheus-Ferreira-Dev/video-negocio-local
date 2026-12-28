import sys,glob
from PIL import Image,ImageDraw
out,cols,*pat=sys.argv[1:];cols=int(cols);fs=[f for p in pat for f in sorted(glob.glob(p))];W=2000//cols
o=Image.new('RGB',(W*cols,(W+16)*-(-len(fs)//cols)),(90,90,110));d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA');s=im.size;im.thumbnail((W-6,W-6));x,y=i%cols*W,i//cols*(W+16);o.paste(im,(x,y+15),im);d.text((x+3,y+2),f.replace('\\','/')[-40:]+f' {s[0]}x{s[1]}',fill='yellow')
o.save(out,quality=88)
