from PIL import Image, ImageFilter
import numpy as np
im=Image.open('site/public/a/basalt.webp').convert('L'); a=np.asarray(im).astype(float)/255
def blur(a,r):
    t=np.tile(a,(3,3)); return np.asarray(Image.fromarray((t*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))[1024:2048,1024:2048]/255.
h=blur(a,1.5)*.5+blur(a,5)*.9+blur(a,14)*1.1
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*9; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*9
n=np.stack([np.clip(.5-gx*.5,0,1),np.clip(.5-gy*.5,0,1),np.clip((h-h.min())/(h.max()-h.min()),0,1)],-1)
Image.fromarray((n*255).astype('uint8')).save('site/public/a/basalt_n.webp',quality=86)
