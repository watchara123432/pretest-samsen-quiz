import sys, os
from PIL import Image
import numpy as np
# usage: crop.py page x0 y0 x1 y1 outname   (coords at 110dpi)
SHADE=152
def crop(page,x0,y0,x1,y1,out,clean=True):
    s=2
    im=Image.open(os.environ.get('HI','/root/w/src/hi')+f'/p-{page:02d}.png').convert('RGB').crop((x0*s,y0*s,x1*s,y1*s))
    if clean:
        a=np.asarray(im).astype(int)
        mx=a.max(2); mn=a.min(2); ch=mx-mn; lum=a.mean(2)
        a2=a.copy()
        light=(ch>=5)&(lum>180)
        a2[light]=255
        mid=(ch>=5)&(lum<=180)&(lum>95)
        a2[mid]=SHADE
        im=Image.fromarray(a2.astype('uint8'))
    im.save('/root/w/out/regular/img/'+out, optimize=True)
if __name__=='__main__':
    p=sys.argv
    crop(int(p[1]),*map(int,p[2:6]),p[6], clean=(len(p)<8))
