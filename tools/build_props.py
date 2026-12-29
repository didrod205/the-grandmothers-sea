# 테왁(박, 스티로폼), 망사리, 빗창, 현무암 6종, 감태, 모자반, 성게, 자리돔. 모양은 코드, 질감 원본은 raw/ref 의 ChatGPT 그림
import bpy,os,math,numpy as np
from mathutils import Vector,noise
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
exec(open('tools/build_shells.py').read().split('# ---------- 전복')[0])
T_='assets/build/tex/'; os.makedirs(T_,exist_ok=True)
def mat(n,c=(1,1,1),rough=.8,tex=None,nrm=None,alpha=False,metal=0,two=False):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(T_+tex),check_existing=True); nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha:
            r=nt.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.4; nt.links.new(t.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Alpha'])
    if nrm:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(T_+nrm),check_existing=True); t.image.colorspace_settings.name='Non-Color'; k=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0],k.inputs['Color']); nt.links.new(k.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=not two
    return m
def mesh(n,v,f,uv=None,m=None,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(x) for x in v],[],f); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if uv is not None:
        l=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li in p.loop_indices:
                u=uv[me.loops[li].vertex_index] if not callable(uv) else uv(p,me.loops[li].vertex_index); l.data[li].uv=u
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def grid(nu,nv,fn,close=False):
    v=[];uv=[];f=[]
    for j in range(nv):
        for i in range(nu): u=i/(nu-1); w=j/(nv-1); v.append(fn(u,w)); uv.append((u,w))
    for j in range(nv-1):
        for i in range(nu-1): a=j*nu+i; f.append((a,a+1,a+nu+1,a+nu))
    return v,f,uv
def tube(path,r,k=6):
    v=[];f=[];P=[Vector(p) for p in path]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); a=d.orthogonal().normalized(); b=d.cross(a); rr=r[i] if hasattr(r,'__len__') else r
        for j in range(k): t=2*math.pi*j/k; v.append(p+(a*math.cos(t)+b*math.sin(t))*rr)
    for i in range(len(P)-1):
        for j in range(k): f.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    return v,f
def nm(h,s): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return Image.fromarray(((n*.5+.5)*255).astype('uint8'))
# ---- 질감
rock=Image.open('raw/ref/rock.png').convert('RGB').resize((1024,1024),3); a=np.asarray(rock)/255.
def tile(a,b=120):   # 이음매 없애기: 반 바퀴 밀어 겹친다
    n=a.shape[0]; s=np.roll(a,(n//2,n//2),(0,1)); x=np.abs(np.arange(n)-n/2+.5); w=np.clip((x-(n/2-b*2))/b,0,1); w=w*w*(3-2*w); W=np.maximum(w[None],w[:,None])[...,None]; return a*(1-W)+s*W
a=tile(a); Image.fromarray((a*255).astype('uint8')).save(T_+'rock.jpg',quality=84); h=nd.gaussian_filter(a.mean(2),1.0,mode='wrap'); nm(h,5).save(T_+'rock_n.jpg',quality=84)
def cut(src,out,size,thr=236):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float); wh=(a.min(2)>thr); lb,n=nd.label(wh); ids=set(np.unique(np.r_[lb[0],lb[-1],lb[:,0],lb[:,-1]]))-{0}; big=[i for i in range(1,n+1) if i in ids]; bg=np.isin(lb,big)
    if n>1 and 'kelp' in src: sz=nd.sum(wh,lb,range(1,n+1)); bg|=np.isin(lb,[i+1 for i,s in enumerate(sz) if s>60])
    al=nd.gaussian_filter((~bg).astype(float),.8); al=np.clip((al-.55)/.4,0,1)
    ys,xs=np.where(al>.5); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); idx=nd.distance_transform_edt(al<.98,return_distances=False,return_indices=True); a=a[idx[0],idx[1]]*(np.array([.72,.66,.60]) if 'kelp' in src else 1)
    r=np.dstack([a,al*255]).astype('uint8')[y0:y1+1,x0:x1+1]; im=Image.fromarray(r); asp=im.size[0]/im.size[1]; im.resize(size,3).save(T_+out); return asp
ka=cut('raw/ref/kelp.png','kelp.png',(384,768)); fa=cut('raw/ref/fish.png','fish.png',(768,384))
net=Image.new('RGBA',(256,256),(0,0,0,0)); d=ImageDraw.Draw(net)
for k in range(-256,512,64):
    for w,c in((9,(38,70,62,255)),(5,(66,112,98,255))): d.line([(k,0),(k+256,256)],fill=c,width=w); d.line([(k+256,0),(k,256)],fill=c,width=w)
net.save(T_+'net.png')
rng=np.random.default_rng(1)
def cloth(c,out,weave=.06,size=512):
    y,x=np.mgrid[0:size,0:size]; n=nd.gaussian_filter(rng.normal(0,1,(size,size)),18,mode='wrap'); n/=np.abs(n).max(); w=np.sin(x*math.pi/2)*np.sin(y*math.pi/2); Image.fromarray((np.clip(np.array(c)[None,None]*(1+weave*w+.16*n)[...,None],0,1)*255).astype('uint8')).save(T_+out,quality=86)
cloth((.86,.36,.10),'orange.jpg')
y,x=np.mgrid[0:512,0:512]; n=nd.gaussian_filter(rng.normal(0,1,(512,512)),(26,26),mode='wrap'); n/=np.abs(n).max(); n2=nd.gaussian_filter(rng.normal(0,1,(512,512)),2,mode='wrap'); n2/=np.abs(n2).max(); Image.fromarray((np.clip(np.array([.60,.47,.31])[None,None]*(1+.22*n+.08*n2)[...,None],0,1)*255).astype('uint8')).save(T_+'gourd.jpg',quality=86)
if __name__=='__main__':
    # ---- 현무암 6종
    reset(); mr=mat('basalt',rough=.93,tex='rock.jpg',nrm='rock_n.jpg'); R=[]
    spec=[(1.0,.55,.9,1),(1.5,.7,1.1,2),(.6,.42,.55,3),(2.2,.5,1.6,4),(.9,1.3,.8,5),(.35,.24,.30,6)]
    for i,(sx,sz,sy,sd) in enumerate(spec):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4 if i<5 else 3,radius=1); o=bpy.context.object; o.name=f'rock{i+1}'; p=get(o); O=Vector((sd*7.3,sd*3.1,sd*1.7))
        for j,v in enumerate(p):
            d_=Vector(v); pl=0
            for k in range(9):   # 깨진 면
                r_=np.random.default_rng(sd*100+k); nn=Vector(r_.normal(size=3)).normalized(); c=d_.dot(nn); lim=.62+.22*r_.random(); 
                if c>lim: d_=d_-nn*(c-lim)*.86
            n_=.16*noise.fractal(d_*1.3+O,1,2,5)+.035*noise.noise(d_*7+O); cell=noise.voronoi(d_*3.2+O)[0][0]; d_=d_*(1+n_-.05*max(0,.25-cell)*4)
            p[j]=(d_.x*sx/2,d_.y*sy/2,d_.z*sz/2)
        p[:,2]-=p[:,2].min()+sz*.10; put(o,p); act(o); bpy.ops.object.shade_smooth(); o.data.materials.append(mr); me=o.data; me.update()
        uv=me.uv_layers[0] if me.uv_layers else me.uv_layers.new()
        for f in me.polygons:
            ax=max(range(3),key=lambda q:abs(f.normal[q])); q=[k for k in range(3) if k!=ax]
            for li in f.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(c[q[0]]*1.1+.37*i,c[q[1]]*1.1)
        R.append(o)
    export(R,'rocks.glb')
    # ---- 감태: 줄기 하나, 잎 6장. COLOR_0.r = 흔들림 세기
    reset(); mk_=mat('kelp',rough=.55,tex='kelp.png',alpha=True,two=True); ms=mat('stipe',(.13,.075,.03),.6)
    P=[]
    st=[(0,0,0),(.012,.004,.12),(.004,.014,.24),(.01,.01,.36)]; v,f=tube(st,[.014,.011,.010,.012],6); P.append(mesh('stipe',v,f,m=ms))
    for r0 in range(7): t=r0/7*2*math.pi; v,f=tube([(0,0,.03),(.035*math.cos(t),.035*math.sin(t),.012),(.075*math.cos(t),.075*math.sin(t),-.01)],[.006,.005,.002],4); P.append(mesh('hold',v,f,m=ms))
    for k in range(6):
        az=k*2.399+.3; L=.50+.10*math.sin(k*2.1); Wd=L*ka*.80; lean=.40+.13*(k%3); r2=np.random.default_rng(k)
        ph=r2.random()*6
        def fn(u,w):
            x=(u-.5)*Wd; s=w*L; ang=lean+1.25*w; hh=.355+s*math.cos(ang*.62)*.95; out=s*math.sin(ang*.62)*1.0; cup=.10*abs(x)+.018*math.sin(w*13+ph+u*5)*(.3+w); 
            X=out; Y=x; Z=hh-abs(x)*.35+cup; return (.01+X*math.cos(az)-Y*math.sin(az),.01+X*math.sin(az)+Y*math.cos(az),Z)
        v,f,uv=grid(5,9,fn); P.append(mesh('blade',v,f,uv,mk_))
    for o in P:
        c=o.data.color_attributes.new('Color','FLOAT_COLOR','POINT')
        for i,vv in enumerate(o.data.vertices): h=min(1,max(0,(vv.co.z**2+vv.co.x**2+vv.co.y**2)**.5/.85)); c.data[i].color=(h,h,h,1)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active=P[-1]; bpy.ops.object.join(); k_=bpy.context.object; k_.name='gamtae'; export([k_],'gamtae.glb',export_attributes=True,export_vertex_color='ACTIVE') if False else None
    # 흔들림은 셰이더에서 꼭짓점 높이로 계산(README). 색 속성은 색을 어둡게 하므로 내보내지 않는다
    for c in list(k_.data.color_attributes): k_.data.color_attributes.remove(c)
    export([k_],'gamtae.glb')
    # ---- 모자반: 가는 줄기와 작은 잎, 공기주머니 (얕은 턱용)
    reset(); m1=mat('mojaban',(.26,.17,.045),.6,two=True); V=[];F=[]
    r3=np.random.default_rng(9)
    for s in range(5):
        a=s*1.26; base=Vector((.02*math.cos(a),.02*math.sin(a),0)); path=[base+Vector((.10*t*math.cos(a)+.03*math.sin(t*5+s),.10*t*math.sin(a)+.03*math.cos(t*4+s),t*(.62+.12*(s%3)))) for t in np.linspace(0,1,8)]
        v,f=tube(path,.0035,3); b=len(V); V+=v; F+=[tuple(i+b for i in q) for q in f]
        for t in range(1,8):
            for k in range(7):
                p0=path[t].lerp(path[t-1],r3.random()); az=r3.random()*6.28; el_=.2+r3.random()*.7; l=.045+.03*r3.random(); d_=Vector((math.cos(az)*math.cos(el_),math.sin(az)*math.cos(el_),math.sin(el_))); s_=d_.cross(Vector((0,0,1))).normalized()*.007
                b=len(V); V+=[p0,p0+d_*l*.5+s_,p0+d_*l,p0+d_*l*.5-s_]; F.append((b,b+1,b+2,b+3))
                if k<2:
                    c=p0+d_*.02; b=len(V); q=.0065; V+=[c+Vector(z)*q for z in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; F+=[(b+i,b+j,b+4) for i,j in((0,2),(2,1),(1,3),(3,0))]+[(b+j,b+i,b+5) for i,j in((0,2),(2,1),(1,3),(3,0))]
    export([mesh('mojaban',V,F,m=m1)],'mojaban.glb')
    # ---- 성게(보라성게)
    reset(); mu=mat('urchin',(.022,.013,.026),.5,two=True); V=[];F=[]; N=150
    v,f,_=grid(13,8,lambda u,w:(.030*math.cos(u*6.2832)*math.sin(w*math.pi),.030*math.sin(u*6.2832)*math.sin(w*math.pi),.020*math.cos(w*math.pi)+.016)); V+=v;F+=f
    r4=np.random.default_rng(4)
    for i in range(N):
        z=1-1.72*(i+.5)/N; t=i*2.39996; r=math.sqrt(1-z*z); d_=(Vector((r*math.cos(t),r*math.sin(t),z))+Vector(r4.normal(size=3))*.10).normalized(); c=Vector((d_.x*.029,d_.y*.029,d_.z*.019+.016)); l=.030+.014*r4.random(); a_=d_.orthogonal().normalized()*.0017; b_=d_.cross(a_); b=len(V); V+=[c+a_,c-a_*.5+b_*.87,c-a_*.5-b_*.87,c+d_*l]; F+=[(b,b+1,b+3),(b+1,b+2,b+3),(b+2,b,b+3)]
    export([mesh('urchin',V,F,m=mu)],'urchin.glb')
    # ---- 자리돔: 그림 윤곽을 부풀린 몸 (앞 = +X, 몸 길이 0.12)
    reset(); mf=mat('jaridom',rough=.5,tex='fish.png',alpha=True,two=True); im=np.asarray(Image.open(T_+'fish.png')).astype(float); al=im[...,3]>120; H_,W_=al.shape
    op=nd.binary_opening(al,iterations=26); dt=nd.distance_transform_edt(op); body=np.sqrt(np.clip(dt/dt.max(),0,1)); body=nd.gaussian_filter(body,6)
    LEN=.12; HT=LEN/fa; V=[];UV=[];F=[]; nu,nv=25,13
    for sd in(1,-1):
        b=len(V)
        for j in range(nv):
            for i in range(nu):
                u=i/(nu-1); w=j/(nv-1); th=body[min(H_-1,int((1-w)*(H_-1))),min(W_-1,int(u*(W_-1)))]; V.append((LEN*(.5-u),sd*(.0125*th+.0002),HT*(w-.5))); UV.append((u,w))
        for j in range(nv-1):
            for i in range(nu-1):
                y0,y1=int((1-(j+1)/(nv-1))*(H_-1)),int((1-j/(nv-1))*(H_-1))+1; x0,x1=int(i/(nu-1)*(W_-1)),int((i+1)/(nu-1)*(W_-1))+1
                if al[y0:y1,x0:x1].any(): a=b+j*nu+i; q=(a,a+1,a+nu+1,a+nu); F.append(q if sd<0 else q[::-1])
    o=mesh('jaridom',V,F,UV,mf); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.delete_loose(); bpy.ops.object.mode_set(mode='OBJECT'); export([o],'jaridom.glb')
    # ---- 테왁과 망사리. 원점 = 수면 높이의 테왁 가운데
    def lathe(n,prof,k,m,uvs=(1,1),wob=0):
        v,f,uv=grid(k+1,len(prof),lambda u,w:(0,0,0)); 
        v=[(prof[j][0]*math.cos(2*math.pi*i/k)*(1+wob*math.sin(i*4*math.pi/k+j*.4)),prof[j][0]*math.sin(2*math.pi*i/k)*(1+wob*math.sin(i*4*math.pi/k+j*.4)),prof[j][1]) for j in range(len(prof)) for i in range(k+1)]
        return mesh(n,v,f,[(u*uvs[0],w*uvs[1]) for u,w in uv],m)
    reset(); mrp=mat('rope',(.50,.42,.28),.95); mrg=mat('rope_g',(.10,.24,.20),.8); mn=mat('net',rough=.8,tex='net.png',alpha=True,two=True); mw=mat('hoop',(.20,.13,.07),.7)
    def bag(n):
        prof=[(.21,-.10),(.235,-.22),(.25,-.36),(.24,-.50),(.19,-.61),(.10,-.67),(.004,-.69)]; o=lathe(n,prof,18,mn,(9,5),.03)
        v,f=tube([(.21*math.cos(t),.21*math.sin(t),-.10) for t in np.linspace(0,2*math.pi,25)],.008,5); h=mesh('h',v,f,m=mw); L=[o,h]
        for k in range(4): t=k*math.pi/2+.4; v,f=tube([(.17*math.cos(t),.17*math.sin(t),-.03),(.21*math.cos(t),.21*math.sin(t),-.10)],.005,4); L.append(mesh('l',v,f,m=mrp))
        return L
    def joinx(L,n):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=n; return o
    def harness(R_,H1,k,m,r=.0055):
        L=[]
        for q in range(k):
            t=q*2*math.pi/k; L.append(mesh('r',*tube([((R_(z)+.003)*math.cos(t),(R_(z)+.003)*math.sin(t),z) for z in np.linspace(H1[0],H1[1],13)],r,4),m=m))
        for z in(H1[0]*.45,H1[1]*.62): L.append(mesh('r',*tube([((R_(z)+.004)*math.cos(t),(R_(z)+.004)*math.sin(t),z) for t in np.linspace(0,2*math.pi,29)],r,4),m=m))
        return L
    mo=mat('orange',rough=.85,tex='orange.jpg'); mg=mat('gourd',rough=.7,tex='gourd.jpg')
    R1=lambda z:.19*max(0,1-abs(z/.115)**2.6)**(1/2.6); zs=[.115*math.sin(t) for t in np.linspace(-math.pi/2,math.pi/2,15)]
    t1=joinx([lathe('b',[(max(.002,R1(z)),z) for z in zs],32,mo,(3,1),.006)]+harness(R1,(-.112,.112),6,mrg),'tewak_foam')
    def R2(z):
        u=(z+.13)/.30; return max(.003,.165*math.sqrt(max(0,1-((u-.42)/.46)**2)) if u<.80 else .165*math.sqrt(max(0,1-(.38/.46)**2))*(1-(u-.80)/.2)**.6*.62+.018)
    zs=list(np.linspace(-.142,.17,22)); R2b=lambda z:float(np.interp(z,zz_,rr_)); 
    pr=[(.003,-.137),(.06,-.133),(.11,-.115),(.148,-.080),(.166,-.035),(.166,.010),(.150,.052),(.118,.088),(.082,.110),(.046,.123),(.022,.130),(.016,.139),(.013,.150),(.003,.152)]; rr_=[a for a,_ in pr]; zz_=[b for _,b in pr]
    t2=joinx([lathe('b',pr,30,mg,(2,1),.004)]+harness(R2b,(-.13,.11),4,mrp,.005),'tewak_gourd')
    bg=joinx(bag('mangsari'),'mangsari')
    export([t1,t2,bg],'tewak.glb')
    # ---- 빗창: 자루 끝 +Z, 날 끝 -Z, 길이 0.27
    reset(); mi=mat('iron',(.20,.17,.145),.55,metal=.75); ms2=mat('strap',(.05,.05,.055),.8)
    v,f,_=grid(2,2,lambda u,w:(0,0,0)); pr=[(-.135,.017,.0012),(-.12,.0185,.002),(-.05,.016,.0032),(.03,.0125,.004),(.095,.009,.0042)]; V=[];F=[]
    for z,w,t in pr: V+=[(-w,-t,z),(w,-t,z),(w,t,z),(-w,t,z)]
    for k in range(len(pr)-1):
        for i in range(4): j=(i+1)%4; F.append((k*4+i,k*4+j,k*4+4+j,k*4+4+i))
    F+=[(3,2,1,0),(16,17,18,19)]; b_=mesh('b',V,F,m=mi,smooth=False)
    r_=mesh('r',*tube([(.017*math.sin(t),0,.108-.017*math.cos(t)) for t in np.linspace(0,2*math.pi,17)],.0042,6),m=mi); s_=mesh('s',*tube([(.004*math.sin(t*2),.05*math.sin(t),.125+.05*(1-math.cos(t))) for t in np.linspace(0,2*math.pi,21)],.0035,5),m=ms2)
    export([joinx([b_,r_,s_],'bitchang')],'bitchang.glb')
