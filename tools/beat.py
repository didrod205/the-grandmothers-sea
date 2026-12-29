# 심장이 물소리보다 얼마나 또렷한가: 100~400Hz 짧은 구간 세기의 위쪽과 가운데 차이(dB)
import sys,numpy as np
x=np.fromfile(sys.argv[1],np.int16).astype(float).reshape(-1,2).mean(1)/32768
for a,b in((14,20),(24,30),(40,47)):
    y=x[a*48000:b*48000]; n=2400; e=[]
    for i in range(0,len(y)-n,n//2): X=np.abs(np.fft.rfft(y[i:i+n]*np.hanning(n)))**2; f=np.fft.rfftfreq(n,1/48000); e.append(10*np.log10(X[(f>=100)&(f<400)].sum()+1e-9))
    print(a,b,'95%-40% =',round(np.percentile(e,95)-np.percentile(e,40),1),'dB')
