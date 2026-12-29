# 커버 두 안과 이미지: 녹화한 작품 화면(글자 없는 프레임)에서 고른다
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import edit,numpy as np
from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(edit.V[:-1])+'/';OUT=R+'final/'
def title(im,x,y,s,ls):
    a=Image.new('L',im.size,0);d=ImageDraw.Draw(a)
    ls=[(l,s) for l in ls];yy=y
    for l,z in ls: d.text((x,yy),l,font=edit.F(z),fill=255,anchor='ls');yy+=int(z*1.02)
    b=np.asarray(a.filter(ImageFilter.GaussianBlur(22)),np.float32)[...,None]/255;m=np.asarray(a,np.float32)[...,None]/255;q=np.asarray(im,np.float32);q=q*(1-np.clip(b*1.1,0,.5))+np.array(edit.DK)*np.clip(b*1.1,0,.5);q=q*(1-m)+np.array(edit.INK)*m;return Image.fromarray(q.astype(np.uint8))
from PIL import ImageEnhance
def fr(s,i): return Image.fromarray(edit.pic(s,i))
A=title(ImageEnhance.Contrast(fr('S1',int(sys.argv[1]) if len(sys.argv)>1 else 201)).enhance(1.12),104,965,172,["The Grandmothers' Sea"]);B=title(fr('S7b',150),1050,820,130,['The',"Grandmothers' Sea"][:0]+["The Grandmothers'",'Sea'])
A.save(OUT+'cover.png');B.save(R+'video/work/cover_b.png')
for n,(s,i) in dict(a01_notched_abalone_1962=('S3b',215),a02_her_hand_1986=('S5',300),a03_your_hand_2026=('S7b',150),a04_the_girl_and_1962=('S9',330),a05_what_you_left=('S10',430)).items(): fr(s,i).save(OUT+n[1:]+'.png')
S=Image.new('RGB',(1620,1100),(30,30,30))
S.paste(A.resize((800,450)),(0,0));S.paste(B.resize((800,450)),(810,0));S.paste(A.resize((400,225),Image.LANCZOS),(0,460));S.paste(B.resize((400,225),Image.LANCZOS),(410,460))
import glob
for k,p in enumerate(sorted(glob.glob(OUT+'0*.png'))): S.paste(Image.open(p).resize((400,225)),(820+(k%2)*405,460+(k//2)*230) if k<4 else (0,700))
S.save(R+'video/work/stills.jpg',quality=88)
