from PIL import Image, ImageFilter
import numpy as np
im=Image.open('raw/ref/rock.png').convert('RGB'); s=min(im.size); im=im.crop((0,0,s,s)).resize((1024,1024),Image.LANCZOS); a=np.asarray(im).astype(float)
b=np.roll(a,(512,512),(0,1)); y,x=np.mgrid[0:1024,0:1024]; d=np.minimum(np.minimum(x,1023-x),np.minimum(y,1023-y))/512.
w=np.clip((d-.04)/.16,0,1)[...,None]; w=w*w*(3-2*w); o=a*w+b*(1-w)
lo=np.asarray(Image.fromarray(np.tile(o,(3,3,1)).astype('uint8')).filter(ImageFilter.GaussianBlur(120)))[1024:2048,1024:2048].astype(float); o=np.clip(o-lo*.6+lo.mean((0,1))*.6,0,255)
im=Image.fromarray(o.astype('uint8')); im.save('site/public/a/basalt.webp',quality=82); print(o.mean((0,1))); im.resize((400,400)).save('/tmp/b.jpg')
