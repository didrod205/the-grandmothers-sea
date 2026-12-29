# 자르기, 글, 소리 섞기. 그림은 전부 돌아가는 작품 화면(frames/). python edit.py [out.mp4] | python edit.py still <초> <파일>
import json,subprocess,sys,os,math,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
V=os.path.dirname(os.path.abspath(__file__))+'/';FF='/opt/homebrew/bin/ffmpeg';FPS=60;SR=48000;W,H=1920,1080
# (컷, 시작, 길이, 앞 컷과 겹쳐 넘어가는 초, 앞에서 어두워졌다 밝아지는 초)
EDL=[('S1',.15,5.0,0,.5),('S2',.3,5.2,0,0),('S3a',.1,2.7,0,0),('S3b',.1,6.6,.5,0),('S4',.75,5.0,0,0),('S5',.5,6.3,0,0),('S6',.75,4.7,0,0),('S7a',.1,3.3,0,0),('S7b',.0,6.9,.5,0),('S8a',.1,2.6,0,.5),('S8b',.1,4.6,.5,0),('S9',.4,8.4,0,.5),('S10',.4,6.4,0,.5),('S11',.8,6.2,0,.3),('S12',.8,9.0,0,.5)]
T=[];t=0
for s,a,d,x,b in EDL: t-=x; T.append((t,s,a,d,x,b)); t+=d
TOTAL=t; N=round(TOTAL*FPS)
at=lambda k:[x for x in T if x[1]==k][0][0]
INK=(238,243,241);DK=(4,22,22)
FN={}
def F(s,k=0):
    if (s,k) not in FN: FN[(s,k)]=ImageFont.truetype(V+('work/GBk3.ttf' if k else 'work/GB.ttf'),s)
    return FN[(s,k)]
C=[] # 시작, 끝, [(글, 크기, 한글)], 가운데 x, 위 y, 줄 간격, 뒤 어둡게
def cap(t0,t1,txt,y=900,size=62,x=960,sh=.55,k=0): C.append((t0,t1,[(l,size,k) for l in txt.split('\n')],x,y,sh))
q=at('S1');cap(q+1.5,q+4.7,'A haenyeo dives on one breath.',y=905)
q=at('S2');cap(q+.15,q+5.1,'1962. You are fifteen.',y=92,size=64,sh=.25);cap(q+.3,q+2.5,'“The shallows are for the grandmothers.',y=905);cap(q+2.6,q+5.15,'Down there is one with a notch. Leave it be.”',y=905)
q=at('S3b');cap(q+1.8,q+3.9,'You could take it.',y=905);cap(q+4.2,q+6.4,'You leave it.',y=905)
q=at('S4');cap(q+.15,q+2.6,'1974',y=92,size=130,sh=.3);cap(q+.5,q+4.7,'Everyone goes down together.',y=905)
q=at('S5');cap(q+.15,q+2.6,'1986',y=92,size=130,sh=.3);cap(q+.9,q+3.6,'The woman who told you is seventy-nine.',y=905);cap(q+3.8,q+6.2,'She leaves it too.',y=905)
q=at('S6');cap(q+.15,q+2.6,'2004',y=92,size=130,sh=.3);cap(q+.5,q+4.5,'The rocks have gone white.',y=905)
q=at('S7a');cap(q+.15,q+2.7,'2026',y=92,size=130,sh=.3);cap(q+.4,q+3.0,'Now you are seventy-nine.',y=905)
q=at('S7b');cap(q+.6,q+3.9,"It is not the same abalone.\nThey don't live that long.",y=860);cap(q+4.1,q+6.7,'Someone kept leaving one.',y=905)
q=at('S8a');cap(q+.5,q+2.4,'Or you took it, in 1962.',y=905)
q=at('S8b');cap(q+1.2,q+4.4,'There was one here.',y=905)
q=at('S9');cap(q+.6,q+4.1,'She is fifteen. It is her first day.',y=905);cap(q+4.5,q+8.2,'This is your first dive.',y=905)
q=at('S10');cap(q+.3,q+6.2,'What you left',y=60,size=60,x=300,sh=0);cap(q+.8,q+6.2,'Every shell comes from the ones you left.',y=935,size=52,sh=.3)
q=at('S11');cap(q+.3,q+6.0,'An AI model made the shell on the left.\nA program grows every other abalone from it.',y=830,size=52)
q=at('S12');cap(q+.6,q+9.5,"The Grandmothers' Sea",y=600,size=106,x=1292,sh=.6);C.append((q+.9,q+9.5,[('할망바당',42,1)],1292,748,0));cap(q+1.5,q+9.5,'didrod205.github.io/the-grandmothers-sea',y=832,size=46,x=1292,sh=.5)
cap(q+2.0,q+9.5,'Opens in a browser. Concept, story, code and film: Claude, an AI.\n3D models: Meshy, CC BY 4.0, modified.',y=930,size=30,x=1292,sh=.45)
YR=json.load(open(V+'years.json')) if os.path.exists(V+'years.json') else []
_c={}
def layer(i):
    if i in _c: return _c[i]
    t0,t1,ls,cx,y,sh=C[i]; h=int(sum(s*1.36 for _,s,_ in ls)); w=int(max(F(s,k).getlength(l) for l,s,k in ls)); px,py=170,90
    A=Image.new('L',(w+2*px,h+2*py),0); d=ImageDraw.Draw(A); yy=py
    for l,s,k in ls: d.text((A.width/2,yy+s*.68),l,font=F(s,k),fill=255,anchor='mm'); yy+=s*1.36
    a=np.asarray(A,np.float32)/255; b1=np.asarray(A.filter(ImageFilter.GaussianBlur(3)),np.float32)/255; b2=np.asarray(A.filter(ImageFilter.GaussianBlur(16)),np.float32)/255
    gy,gx=np.mgrid[0:A.height,0:A.width]; r=np.sqrt(((gx-A.width/2)/(A.width/2))**2+((gy-A.height/2)/(A.height/2))**2); g=np.clip(1-r,0,1); g=g*g*(3-2*g)*sh
    dark=1-(1-np.clip(b1*1.0,0,.75))*(1-np.clip(b2*1.1,0,.6))*(1-g)
    _c[i]=(a[...,None],dark[...,None],int(cx-A.width/2),int(y-py)); return _c[i]
def put(im,a,dark,x,y,k):
    x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+a.shape[1]),min(H,y+a.shape[0]);a=a[y0-y:y1-y,x0-x:x1-x]*k;dark=dark[y0-y:y1-y,x0-x:x1-x]*k
    r=im[y0:y1,x0:x1].astype(np.float32); r=r*(1-dark)+np.array(DK,np.float32)*dark; r=r*(1-a)+np.array(INK,np.float32)*a; im[y0:y1,x0:x1]=np.clip(r,0,255).astype(np.uint8)
_t={}
def small(im,l,s,x,y,k=1):
    if (l,s) not in _t:
        w=int(F(s).getlength(l));A=Image.new('L',(w+60,int(s*1.4)+50),0);ImageDraw.Draw(A).text((A.width/2,A.height/2),l,font=F(s),fill=255,anchor='mm');a=np.asarray(A,np.float32)/255;b=np.asarray(A.filter(ImageFilter.GaussianBlur(3)),np.float32)/255;b2=np.asarray(A.filter(ImageFilter.GaussianBlur(10)),np.float32)/255;_t[(l,s)]=(a[...,None],(1-(1-np.clip(b,0,.8))*(1-np.clip(b2,0,.6)))[...,None])
    a,d=_t[(l,s)];put(im,a,d,int(x-a.shape[1]/2),int(y-a.shape[0]/2),k)
MT={}
def meta(s):
    if s not in MT: MT[s]=json.load(open(f'{V}frames/{s}/meta.json'))
    return MT[s]
sm=lambda u:max(0,min(1,u))**2*(3-2*max(0,min(1,u)))
def fade(M,i,key,fr=36):
    lo=max(0,i-fr);return sum(m[key] for m in M[lo:i+1])/(i-lo+1)
def pic(s,i):
    M=meta(s);i=min(i,len(M)-1);im=np.array(Image.open(f'{V}frames/{s}/{i:05d}.jpg').convert('RGB'))
    if s=='S9':
        k=sm(fade(M,i,'ln'));m=M[i]
        if k>0:
            z=float(m['ls'][6:-1]) if m['ls'].startswith('scale(') else 1
            D=int(390*z);x1=1920-77;x0=x1-D;y0=54;L=Image.open(f'{V}frames/{s}/l{i:05d}.jpg').convert('RGB').resize((D,D),Image.LANCZOS);L=ImageEnhance.Brightness(ImageEnhance.Color(L).enhance(1.15)).enhance(1.4)
            if ('mask',D) not in _t:
                q=Image.new('RGBA',(D*2+40,D*2+40),(0,0,0,0));d=ImageDraw.Draw(q);d.ellipse((0,0,D*2+39,D*2+39),fill=(93,106,104,255));d.ellipse((4,4,D*2+35,D*2+35),fill=(27,35,34,255));_t[('mask',D)]=np.asarray(q.resize((D+20,D+20),Image.LANCZOS),np.float32);c=Image.new('L',(D*2,D*2),0);ImageDraw.Draw(c).ellipse((0,0,D*2-1,D*2-1),fill=255);_t[('in',D)]=np.asarray(c.resize((D,D),Image.LANCZOS),np.float32)/255
            q=_t[('mask',D)];a=q[...,3:]/255*k;r=im[y0-10:y0+D+10,x0-10:x0+D+10];r[:]=(r*(1-a)+q[...,:3]*a).astype(np.uint8);a=_t[('in',D)][...,None]*k;r=im[y0:y0+D,x0:x0+D];r[:]=(r*(1-a)+np.asarray(L,np.float32)*a).astype(np.uint8)
            small(im,'1962, you',38,x0+D/2,y0+D+42,k)
        k=sm(fade(M,i,'on'))
        if k>0 and m['tx']==m['tx']: small(im,'2026, her',34,m['tx'],max(110,m['ty']-24),k)
    if s=='S10':
        for y,x,yy in YR: small(im,y,28,x,yy)
    return im
def frame(n):
    t=n/FPS;im=None
    for j,(a,s,st,d,x,b) in enumerate(T):
        if a-1e-6<=t<a+d-1e-6:
            p=pic(s,round((st+t-a)*FPS));k=1.
            if b and t-a<b: k=sm((t-a)/b)
            nx=T[j+1] if j+1<len(T) else None
            if nx and nx[5] and a+d-t<nx[5]*.6: k*=sm((a+d-t)/(nx[5]*.6))
            if nx is None and a+d-t<.7: k*=sm((a+d-t)/.7)
            if k<1: p=(p*k).astype(np.uint8)
            if im is not None and x: u=sm((t-a)/x);im=(im*(1-u)+p*u).astype(np.uint8)
            else: im=p
    for i,c in enumerate(C):
        if c[0]<=t<c[1]:
            k=sm((t-c[0])/.4)*sm((c[1]-t)/.35)
            if t>TOTAL-.7: k*=sm((TOTAL-t)/.7)
            a,d,x,y=layer(i);put(im,a,d,x,y,k)
    return im
def seg(a):
    i,n0,n1=a;p=subprocess.Popen([FF,'-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',f'{V}work/seg{i:02d}.mp4'],stdin=subprocess.PIPE)
    for n in range(n0,n1): p.stdin.write(frame(n).tobytes())
    p.stdin.close();return p.wait()
def audio():
    A=np.zeros((int((TOTAL+1)*SR),2),np.float32)
    for j,(a,s,st,d,x,b) in enumerate(T):
        w=np.fromfile(f'{V}frames/{s}/a.f32',np.float32).reshape(-1,2);f0=max(x,b*.6,.06);tail=min(.35,len(w)/SR-st-d) if j+1<len(T) else 0;w=w[int(st*SR):int((st+d+tail)*SR)].copy();n=len(w);i=int(f0*SR);w[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None];o=max(int(.06*SR),int((tail or 1.4)*SR));w[-o:]*=np.cos(np.linspace(0,np.pi/2,o))[:,None];p=int(a*SR);A[p:p+n]+=w[:len(A)-p]
    A=A[:int(TOTAL*SR)];A.tofile(V+'work/mix.f32')
    m=lambda f:subprocess.run([FF,'-nostdin','-hide_banner',*f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]
    s=m(['-f','f32le','-ar','48000','-ac','2','-i',V+'work/mix.f32']);I=float(s.split('I:')[1].split('LUFS')[0]);g=-14.2-I
    for _ in range(3):
        subprocess.run([FF,'-nostdin','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i',V+'work/mix.f32','-af',f'volume={g}dB,aresample=192000,alimiter=limit=-2.2dB:level=false:attack=4:release=90,aresample=48000','-c:a','pcm_s24le',V+'work/mix.wav']);s=m(['-i',V+'work/mix.wav']);I2=float(s.split('I:')[1].split('LUFS')[0]);g+=-14.2-I2
    print('LUFS in',I,'out',I2,'peak',s.split('Peak:')[1].split('dB')[0].strip())
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='still': Image.fromarray(frame(round(float(sys.argv[2])*FPS))).save(sys.argv[3],quality=92);sys.exit()
    out=sys.argv[1] if len(sys.argv)>1 else V+'grandmothers_sea_v1.mp4';K=10;S=[(i,N*i//K,N*(i+1)//K) for i in range(K)]
    with Pool(6) as p: r=p.map(seg,S,chunksize=1)
    assert not any(r);open(V+'work/list.txt','w').write(''.join(f"file 'seg{i:02d}.mp4'\n" for i in range(K)));audio()
    subprocess.run([FF,'-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',V+'work/list.txt','-i',V+'work/mix.wav','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart','-shortest',out],check=True);print(out,round(TOTAL,2),'s',N)
