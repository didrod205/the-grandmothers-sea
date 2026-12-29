# python tools/grid.py out.jpg cols width files...
import sys; from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=max(int(i.height*w/i.width) if i.width>=i.height else int(w*.625) for i in I); r=-(-len(I)//c); S=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(I):
    if i.width<i.height: j=i.resize((int(i.width*h/i.height),h)); S.paste(j,(k%c*w+(w-j.width)//2,k//c*h))
    else: S.paste(i.resize((w,int(i.height*w/i.width))),(k%c*w,k//c*h))
S.save(o,quality=88)
