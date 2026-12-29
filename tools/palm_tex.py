import numpy as np; from PIL import Image; from scipy import ndimage as nd
im=Image.open('raw/ref/handpalm.png').convert('RGB'); A=np.asarray(im).astype(float); m=nd.gaussian_filter(A[...,0]-A[...,2],1.2)>16; lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=nd.binary_erosion(nd.binary_fill_holes(lab==1+np.argmax(sz)),iterations=5)
i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); Image.fromarray(A[i[0],i[1]].astype('uint8')).resize((512,768),Image.LANCZOS).save('site/public/a/handpalm.webp',quality=82,method=6); print(im.size,m.mean())
