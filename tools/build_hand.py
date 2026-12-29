# 손: 위에서 본 손 사진(ChatGPT 그림)의 윤곽을 부풀려 3D 로 만들고 같은 사진을 그대로 입힌다. 뼈 16개.
# 좌표: 손목 원점, +Y 손가락 쪽, +Z 손등, 왼손. 사진과 같은 평면 투영이라 손톱과 주름이 제자리에 온다
import sys,numpy as np,math
from PIL import Image,ImageFilter
from scipy import ndimage as nd
import bpy
from mathutils import Vector
name,src,JS=sys.argv[1],sys.argv[2],__import__('json').load(open(sys.argv[3]))
im=Image.open(src).convert('RGB'); W0,H0=im.size; A=np.asarray(im).astype(float)
# 배경은 무채색, 살은 붉은 쪽
sat=A[...,0]-A[...,2]; bg=np.median(A[:40,:40].reshape(-1,3),0); d=np.abs(A-bg).max(-1); m=(nd.gaussian_filter(sat,1.2)>14)|(nd.gaussian_filter(d,1.2)>38)
lab,n=nd.label(m); sz=nd.sum(m,lab,range(1,n+1)); m=nd.binary_fill_holes(lab==1+np.argmax(sz))
S=JS['scale'] # px -> m
f=4; M=np.asarray(Image.fromarray((m*255).astype('uint8')).resize((W0//f,H0//f),Image.LANCZOS)).astype(float)/255; M=nd.gaussian_filter(M,1.0); b=M>.5; px=S*f
D=nd.distance_transform_edt(np.pad(b,((0,40),(0,0)),mode='edge'))[:b.shape[0]]*px
# 자리마다 가장 가까운 등뼈(깊이 능선)의 반지름
rid=(D==nd.maximum_filter(D,5))&(D>.0025); idx=nd.distance_transform_edt(~rid,return_distances=False,return_indices=True); R=D[idx[0],idx[1]]; R=nd.gaussian_filter(R*b,3)/np.maximum(nd.gaussian_filter(b*1.,3),1e-3); R=np.maximum(R,D+1e-5)
RM=.0135; Rl=np.minimum(R,RM*1.25); T=np.minimum(R*.90,RM); u=np.clip(D/Rl,0,1); h=T*np.sqrt(np.clip(1-(1-u)**2,0,1))
h=nd.gaussian_filter(h,1.1)*b
# 손등의 굴곡: 사진의 넓은 명암(힘줄, 핏줄, 마디)을 얕게 돋운다
L=np.asarray(im.convert('L').resize((W0//f,H0//f),Image.LANCZOS)).astype(float)/255; Lm=nd.gaussian_filter(L*b,14)/np.maximum(nd.gaussian_filter(b*1.,14),1e-3); bump=(nd.gaussian_filter(L,1.6)-Lm)*b*np.clip(D/.004,0,1)
top=h*1.0+JS.get('bump',.006)*bump; bot=-h*.92
wy,wx=JS['wrist']; H1,W1=b.shape
ys,xs=np.nonzero(b); 
st=2; g=b[::st,::st]; ty=top[::st,::st]; by=bot[::st,::st]; hh,ww=g.shape
vid=-np.ones((2,hh,ww),int); V=[];UV=[]
for k,z in((0,ty),(1,by)):
    for i in range(hh):
        for j in range(ww):
            if g[i,j]: vid[k,i,j]=len(V); X=j*st*f+f/2; Y=i*st*f+f/2; V.append(((X-wx)*S,(wy-Y)*S,z[i,j])); UV.append((X/W0,1-Y/H0))
F=[]; E={}
def add(a,b_,c,d_): F.append((a,b_,c,d_))
for i in range(hh-1):
    for j in range(ww-1):
        if g[i,j] and g[i+1,j] and g[i,j+1] and g[i+1,j+1]:
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; a=[vid[0][p] for p in q]; add(*a); a=[vid[1][p] for p in q][::-1]; add(*a)
            for e in range(4): p0,p1=q[e],q[(e+1)%4]; E[(p0,p1)]=E.get((p0,p1),0)+1
for (p0,p1) in E:
    if (p1,p0) not in E: F.append((vid[0][p1],vid[0][p0],vid[1][p0],vid[1][p1]))
V=np.array(V); UV=np.array(UV)
me=bpy.data.meshes.new(name); bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
# 가장자리 계단 없애기
s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=5; bpy.ops.object.modifier_apply(modifier='s')
s=o.modifiers.new('d','DECIMATE'); s.ratio=min(1,JS.get('tris',9000)/(2*len(o.data.polygons))); bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth()
P=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)
uv=o.data.uv_layers.new(name='uv'); li=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',li); q=np.stack([(P[:,0]/S+wx)/W0,1-(wy-P[:,1]/S)/H0],1)[li]; uv.data.foreach_set('uv',q.ravel())
# 뼈: 사진에서 짚은 마디(px)
to=lambda p:np.array([(p[0]-wx)*S,(wy-p[1])*S,0.]); fin=JS['fingers']; B={'palm':(to((wx,wy)),to(fin['mid'][0]))}; par={}
for k,pts in fin.items():
    for i in range(3): B[f'{k}{i}']=(to(pts[i]),to(pts[i+1])); par[f'{k}{i}']='palm' if i==0 else f'{k}{i-1}'
ad=bpy.data.armatures.new('hrig'); rig=bpy.data.objects.new('hrig',ad); bpy.context.scene.collection.objects.link(rig); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,c) in B.items(): e=ad.edit_bones.new(n); e.head=a; e.tail=c; e.align_roll(Vector((0,0,1)))
for n,q in par.items(): ad.edit_bones[n].parent=ad.edit_bones[q]
bpy.ops.object.mode_set(mode='OBJECT')
names=list(B); wt=np.zeros((len(P),len(names)))
def seg(p,a,c): ab=c-a; t=((p-a)@ab)/(ab@ab); return t,np.linalg.norm(p[:,:2]-(a+np.clip(t,0,1)[:,None]*ab)[:,:2],axis=1)
ds=np.stack([np.min([seg(P,*B[f'{k}{i}'])[1] for i in range(3)],0) for k in fin],1); wf=np.argmin(ds,1); ss=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
for fi,k in enumerate(fin):
    I=wf==fi; p=P[I]; q=[seg(p,*B[f'{k}{i}']) for i in range(3)]; L_=[np.linalg.norm(B[f'{k}{i}'][1]-B[f'{k}{i}'][0]) for i in range(3)]; bl=.0075
    a0=ss(q[0][0]*L_[0],-.010,.010); a1=ss(q[1][0]*L_[1],-bl,bl); a2=ss(q[2][0]*L_[2],-bl,bl)
    near=np.clip(1-(np.min([x[1] for x in q],0)-.013)/.012,0,1) if k!='thumb' else np.clip(1-(np.min([x[1] for x in q],0)-.016)/.016,0,1)
    a0=a0*near; a1*=a0; a2*=a1; w=np.zeros((I.sum(),len(names))); w[:,0]=1-a0; w[:,names.index(k+'0')]=a0-a1; w[:,names.index(k+'1')]=a1-a2; w[:,names.index(k+'2')]=a2; wt[I]=w
# 이웃끼리 고르게
adj=np.array([e.vertices[:] for e in o.data.edges]); 
for _ in range(3):
    s=wt.copy(); c=np.ones(len(P)); np.add.at(s,adj[:,0],wt[adj[:,1]]); np.add.at(s,adj[:,1],wt[adj[:,0]]); np.add.at(c,adj.ravel(),1); wt=s/c[:,None]
for i,n in enumerate(names):
    vg=o.vertex_groups.new(name=n)
    for v in np.nonzero(wt[:,i]>.004)[0]: vg.add([int(v)],float(wt[v,i]),'REPLACE')
o.parent=rig; o.modifiers.new('a','ARMATURE').object=rig
# 질감: 배경 자리는 가까운 살색으로 메운다. 알파 자리에 잔주름 높이
ts=(768,1152); T0=A/255; idx=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=5),return_distances=False,return_indices=True); T0=T0[idx[0],idx[1]]; t=Image.fromarray((T0*255).clip(0,255).astype('uint8')).resize(ts,Image.LANCZOS)
gl=np.asarray(t.convert('L')).astype(float)/255; hp=.65*(gl-nd.gaussian_filter(gl,3))*5+.75*(nd.gaussian_filter(gl,2)-nd.gaussian_filter(gl,16))*3.2
nx=-nd.sobel(hp,1)*JS.get('nrm',.55); ny=nd.sobel(hp,0)*JS.get('nrm',.55); nz=np.ones_like(nx); ln=np.sqrt(nx*nx+ny*ny+1); N=np.stack([nx/ln,ny/ln,nz/ln],-1)*.5+.5
t.save(f'site/public/a/{name}.webp',quality=86,method=6); Image.fromarray((N*255).astype('uint8')).save(f'site/public/a/{name}_n.webp',quality=84,method=6)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'assets/build/{name}.glb',export_format='GLB',use_selection=True,export_materials='NONE',export_animations=False)
print(name,'verts',len(o.data.vertices),'tris',sum(len(p.vertices)-2 for p in o.data.polygons),'size',np.ptp(P,0))
