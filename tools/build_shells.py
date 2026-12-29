# 전복, 소라: Meshy 원본 -> 웹용. 전복은 등 쪽만 살리고 지어낸 뒷면은 오목한 안쪽(진주층)으로 눌러 다시 만든다.
import bpy,os,numpy as np,math
from mathutils import Vector
OUT='assets/build/'
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def load(k):
    reset(); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'raw/meshy6lite/{k}.glb'))
    o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    return o
def get(o):
    a=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def put(o,a): o.data.vertices.foreach_set('co',a.ravel()); o.data.update()
def dup(o,n):
    c=o.copy(); c.data=o.data.copy(); c.name=n; bpy.context.scene.collection.objects.link(c); return c
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def decimate(o,t):
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,t/len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); bpy.ops.object.shade_smooth()
def bake(hi,lo,name,size,ext):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.device='CPU'
    m=bpy.data.materials.new(name); m.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(m)
    nt=m.node_tree; tn=nt.nodes.new('ShaderNodeTexImage'); res={}
    for kind in ('col','nrm','rgh'):
        im=bpy.data.images.new(f'{name}_{kind}',size,size); 
        if kind!='col': im.colorspace_settings.name='Non-Color'
        tn.image=im; nt.nodes.active=tn
        bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo
        kw=dict(use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*2,margin=8)
        if kind=='col': bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},**kw)
        elif kind=='nrm': bpy.ops.object.bake(type='NORMAL',**kw)
        else: bpy.ops.object.bake(type='ROUGHNESS',**kw)
        res[kind]=im
    nt.nodes.remove(tn); b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=res['col']; nt.links.new(t.outputs[0],b.inputs['Base Color'])
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=res['nrm']; n=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],n.inputs['Color']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.72
    return res
def export(objs,f,**k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT+f),export_format='GLB',use_selection=True,export_image_format='JPEG',export_image_quality=86,export_yup=True,**k)
    print('OUT',f,os.path.getsize(OUT+f),[len(o.data.polygons) for o in objs if o.type=='MESH'])
# ---------- 전복
o=load('abalone'); p=get(o)
q=np.c_[-p[:,0],p[:,2],p[:,1]]          # 등(+Z). 이 원본은 등이 +Y 를 본다
xy=q[:,:2]-q[:,:2].mean(0); w,v=np.linalg.eigh(np.cov(xy.T)); a=v[:,1]*np.sign(v[0,1]); R=np.array([[a[0],a[1]],[-a[1],a[0]]]); q[:,:2]=xy@R.T
L=np.ptp(q[:,0]); q/=L; q[:,:2]-=(q[:,:2].max(0)+q[:,:2].min(0))/2
# 가장자리 높이(이음매)를 각도별로 찾는다: 반지름이 가장 큰 꼭짓점들의 z
th=np.arctan2(q[:,1]/.68,q[:,0]); r=np.hypot(q[:,0],q[:,1]/.68); B=72; ib=((th+np.pi)/(2*np.pi)*B).astype(int)%B
rim=np.array([np.median(q[ib==i][np.argsort(-r[ib==i])[:12],2]) for i in range(B)]); rr=np.array([np.sort(r[ib==i])[-8] for i in range(B)])
def lut(t,ang):
    x=(ang+np.pi)/(2*np.pi)*B-.5; i=np.floor(x).astype(int); f=x-i; return t[i%B]*(1-f)+t[(i+1)%B]*f
sm=lambda t:(np.roll(t,1)+2*t+np.roll(t,-1))/4
rim=sm(sm(sm(rim))); q[:,2]-=lut(rim,th)
print('dome',q[:,2].max(),'back',q[:,2].min(),'w',np.ptp(q[:,1]))
hi=o; put(hi,q)
# Meshy 껍데기는 속이 빈 두 겹이라 안쪽 벽이 있다. 위아래에서 광선을 쏘아 가려진 면을 지운다
import bmesh; from mathutils.bvhtree import BVHTree
bm=bmesh.new(); bm.from_mesh(hi.data); bv=BVHTree.FromBMesh(bm); kill=[]
for f in bm.faces:
    c=f.calc_center_median(); s_=1 if f.normal.z>=0 else -1
    if abs(f.normal.z)<.05: s_=1 if c.z>0 else -1
    h=bv.ray_cast(Vector((c.x,c.y,s_)),Vector((0,0,-s_)))
    if h[0] is not None and s_*(h[0].z-c.z)>.035: kill.append(f)
print('속벽',len(kill),'/',len(bm.faces)); bmesh.ops.delete(bm,geom=kill,context='FACES')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6)
seen=set(); isl=[]
for v0 in bm.verts:
    if v0 in seen: continue
    st=[v0]; seen.add(v0); I=[]
    while st:
        v=st.pop(); I.append(v)
        for e in v.link_edges:
            w=e.other_vert(v)
            if w not in seen: seen.add(w); st.append(w)
    isl.append(I)
isl.sort(key=len); print('덩어리',[len(i) for i in isl[-5:]])
for I in isl:
    if len(I)<800: bmesh.ops.delete(bm,geom=I,context='VERTS')
bm.to_mesh(hi.data); bm.free(); q=get(hi)
lo=dup(o,'shell'); decimate(lo,2500); pl=get(lo)
# 앞뒤 판정: 연결된 면의 방향
me=lo.data; back=np.zeros(len(pl),bool)
nz=np.zeros(len(pl)); 
for f in me.polygons:
    for vi in f.vertices: nz[vi]+=f.normal.z*f.area
back=(pl[:,2]<-.004)&(nz<0)
# 안쪽 오목면: 둘레에서 0, 가운데로 갈수록 등 두께의 55%까지 올라간다
t=np.arctan2(pl[:,1]/.68,pl[:,0]); rn=np.clip(np.hypot(pl[:,0],pl[:,1]/.68)/lut(sm(rr),t),0,1)
from scipy.interpolate import griddata; from scipy import ndimage as nd2
fr_=(~back)&(pl[:,2]>.002); gx=np.linspace(-.52,.52,105); GX,GY=np.meshgrid(gx,gx); H=griddata(pl[fr_][:,:2],pl[fr_][:,2],(GX,GY),method='linear'); H=np.nan_to_num(H,nan=0.); H=np.minimum(H,nd2.minimum_filter(H,5)); H=nd2.gaussian_filter(H,1.5)
hz=lambda P:nd2.map_coordinates(H,[(P[:,1]+.52)/1.04*104,(P[:,0]+.52)/1.04*104],order=1)
new=pl.copy(); new[back,2]=.74*hz(pl[back])-.012
under=(~back)&(pl[:,2]<0); new[under,2]*=.25
# UV: 등 위쪽 절반, 안쪽 아래 절반
put(lo,new)
uv=me.uv_layers[0]; ex=.52
fb=[sum(back[v] for v in f.vertices)>=2 or f.normal.z<-.15 for f in me.polygons]
for f,bk in zip(me.polygons,fb):
    for li in f.loop_indices:
        x,y,_=pl[me.loops[li].vertex_index]; u=x/(2*ex)+.5; vv=y/(2*.38)+.5
        uv.data[li].uv=(u*.98+.01,(vv*.48+.01) if bk else (vv*.48+.51))
# 굽기는 모양을 바꾸기 전 저폴리에서(등만 필요)
put(lo,pl); res=bake(hi,lo,'abalone',1024,.02); put(lo,new)
# 아래 절반 그림: 진주층
for kind in ('col','nrm'):
    im=res[kind]; n=im.size[0]; A=np.array(im.pixels[:]).reshape(n,n,4)
    if kind=='col':
        yy,xx=np.mgrid[0:n//2,0:n]/n; uu=(xx-.5)*2; vv2=(yy*4-1)
        rad=np.hypot(uu,vv2); from scipy import ndimage as nd_; rn_=np.random.default_rng(2).normal(size=(n//2,n)); w1=nd_.gaussian_filter(rn_,(14,40)); w1/=np.abs(w1).max(); w2=nd_.gaussian_filter(rn_,(5,12)); w2/=np.abs(w2).max()
        h=np.clip(.5+.45*np.sin(5*rad+5*w1)+.35*w2,0,1); 
        c=np.stack([.70+.10*h,.74-.02*h,.72+.08*(1-h)],-1)*(1-.10*np.clip(rad-.75,0,1)[...,None]*4)
        ms=np.exp(-((uu-.05)**2+(vv2-.0)**2)/.05)[...,None]; c=c*(1-.18*ms)+np.array([.80,.72,.60])*.18*ms
        A[:n//2,:,:3]=np.clip(c,0,1); A[...,3]=1
    else: A[:n//2,:,:3]=(.5,.5,1)
    im.pixels[:]=A.ravel(); im.update()
for ex_ in list(me.color_attributes): me.color_attributes.remove(ex_)
# 살(발): 바위에 붙는 근육과 검은 가장자리
N=48; vs=[];fs=[]
rings=[(0,-.075),(.45,-.075),(.72,-.066),(.86,-.045),(.93,-.014),(.84,-.004)]
for k,(s,z) in enumerate(rings):
    for i in range(N):
        a=-np.pi+2*np.pi*i/N; R0=lut(sm(sm(rr)),np.array([a]))[0]; fr=1+(.018*math.sin(i*5.1)+.012*math.sin(i*11.3) if k==4 else 0)
        vs.append((math.cos(a)*R0*s*fr,math.sin(a)*R0*s*fr*.68,z))
for k in range(len(rings)-1):
    for i in range(N): j=(i+1)%N; f=(k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i); fs.append(f if k else f[1:] )
mf=bpy.data.meshes.new('foot'); mf.from_pydata(vs,[],fs); foot=bpy.data.objects.new('foot',mf); bpy.context.scene.collection.objects.link(foot)
col=mf.color_attributes.new('Color','FLOAT_COLOR','POINT')
for i,v in enumerate(vs):
    k=i//N; col.data[i].color={0:(.62,.47,.30,1),1:(.60,.45,.28,1),2:(.42,.31,.20,1),3:(.10,.08,.06,1),4:(.05,.045,.04,1),5:(.05,.045,.04,1)}[k]
act(foot); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('foot'); m.use_nodes=True; vc=m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Color'; m.node_tree.links.new(vc.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45; mf.materials.append(m)
for k_ in('col','nrm'): res[k_].save_render('/tmp/ab_'+k_+'.png') if False else (setattr(res[k_],'filepath_raw','/tmp/ab_'+k_+'.png'),setattr(res[k_],'file_format','PNG'),res[k_].save())
export([lo,foot],'abalone.glb')
# ---------- 소라
o=load('sora'); p=get(o); p/=np.ptp(p[:,2]); p-=(p.max(0)+p.min(0))/2; put(o,p)
lo=dup(o,'sora'); decimate(lo,2600)
act(lo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
bake(o,lo,'sora',1024,.03)
export([lo],'sora.glb')
