import sys,glob,os
from PIL import Image
T=sys.argv[1]; names=sys.argv[2].split(','); mob=sys.argv[3].split(',')
W,H=640,400; n=len(names); rows=(n+2)//3; S=Image.new('RGB',(W*3,rows*H+520),(12,28,28))
for i,k in enumerate(names):
    p=f'{T}/{k}.jpg'
    if os.path.exists(p): im=Image.open(p).convert('RGB'); S.paste(im.resize((W,H)),((i%3)*W,(i//3)*H)); im.save(f'shots/{k}.jpg',quality=88)
for i,k in enumerate(mob):
    p=f'{T}/{k}.jpg'
    if os.path.exists(p): im=Image.open(p).convert('RGB'); S.paste(im.resize((236,510)),(i*250,rows*H+5)); im.save(f'shots/{k}.jpg',quality=88)
S.save('shots/contact_sheet.jpg',quality=85); print(S.size)
