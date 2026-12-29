import sys,numpy as np
out=sys.argv[1]; L=[]
for f in sys.argv[2:]:
    x=np.fromfile(f,np.int16).astype(float).reshape(-1,2).mean(1)/32768; n=4096; h=max(256,len(x)//900); W=np.hanning(n); X=np.array([np.abs(np.fft.rfft(x[i:i+n]*W)) for i in range(0,len(x)-n,h)]).T; fr=np.fft.rfftfreq(n,1/48000); fy=np.geomspace(40,12000,300)[::-1]; S=20*np.log10(np.array([X[np.argmin(abs(fr-a))] for a in fy])+1e-6); S=np.clip((S+30)/70,0,1)*255; L.append(S.astype('uint8')[:, np.linspace(0,S.shape[1]-1,900).astype(int)])
    if 'mix' not in f:
        e=(X**2).sum(1); b=lambda a,c:10*np.log10(e[(fr>=a)&(fr<c)].sum()+1e-9); print(f.split('/')[-1],'30-100Hz',round(b(30,100),1),'100-400Hz',round(b(100,400),1),'400-3000Hz',round(b(400,3000),1)); m=X[(fr>500)&(fr<2500)]; ff=fr[(fr>500)&(fr<2500)]; pk=[(round(i*h/48000,2),int(ff[m[:,i].argmax()])) for i in range(0,m.shape[1],max(1,m.shape[1]//16)) if m[:,i].max()>3]; print('  ',pk if 'wh' in f else '')
A=np.vstack(L); open(out,'wb').write(b'P5 %d %d 255\n'%(A.shape[1],A.shape[0])+A.tobytes())
