# 해녀: Meshy 원본 -> 1.5m, 1.6만 삼각형, 뼈 18개, 동작 6개, 옷 두 벌(고무옷 wetsuit, 물소중이와 물적삼 mulot)
import bpy,os,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
exec(open('tools/build_shells.py').read().split('# ---------- 전복')[0])
o=load('diver'); p=get(o); s=1.5/np.ptp(p[:,2]); p*=s; p[:,2]-=p[:,2].min(); p[:,0]-=(p[:,0].max()+p[:,0].min())/2
# 물안경 알: 공처럼 튀어나온 것을 납작하게
c=np.array([.0,0,1.36]); 
front=(np.hypot(p[:,0]-c[0],p[:,2]-1.355)<.062)&(p[:,1]<0)
print('mask', p[front][:,1].min(), np.median(p[front][:,1]))
ring=(np.abs(np.hypot(p[:,0]-c[0],p[:,2]-1.355)-.072)<.008)&(p[:,1]<0); yr=np.percentile(p[ring][:,1],15); print('ring y',yr)
fr=front&(p[:,1]<yr); p[fr,1]=yr+(p[fr,1]-yr)*.25
# 물안경 깊이를 줄여 얼굴에 붙인다(앞으로 7.6cm 나온 것을 4.4cm 로). 뒤통수도 조금 줄인다
sm_=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
rm=np.hypot(p[:,0],p[:,2]-1.355); wm=(1-sm_(rm,.092,.108))*(p[:,1]<-.082); p[:,1]=np.where(wm>0,p[:,1]*(1-wm)+(-.082+(p[:,1]+.082)*.57)*wm,p[:,1])
bk=sm_(p[:,2],1.27,1.33)*(p[:,1]>.0); p[:,1]=p[:,1]*(1-.10*bk)
put(o,p); decimate(o,16500); p=get(o)
# 두건 앞 가장자리의 홈을 펴서 볼이 이어지게
vg=o.vertex_groups.new(name='ck'); wk=sm_(p[:,2],1.243,1.255)*(1-sm_(p[:,2],1.318,1.33))*sm_(p[:,1],-.108,-.092)*(1-sm_(p[:,1],-.03,-.012))
for i in np.nonzero(wk>.02)[0]: vg.add([int(i)],float(wk[i]),'REPLACE')
md=o.modifiers.new('ck','SMOOTH'); md.factor=.6; md.iterations=22; md.vertex_group='ck'; bpy.ops.object.modifier_apply(modifier='ck'); o.vertex_groups.remove(o.vertex_groups['ck'])
o.name='wetsuit'; p=get(o)
print('bbox',p.min(0),p.max(0))
# 뼈 위치(정면 그림에서 잰 자리)
def med(z,x0,x1): 
    m=(np.abs(p[:,2]-z)<.02)&(p[:,0]>x0)&(p[:,0]<x1); q=p[m]; return Vector(((q[:,0].min()+q[:,0].max())/2,(q[:,1].min()+q[:,1].max())/2,z))
hipc=med(.70,-.2,.2)
J={'hips':(hipc,med(.84,-.2,.2)),'spine':(med(.84,-.2,.2),med(1.02,-.16,.16)),'chest':(med(1.02,-.16,.16),med(1.21,-.08,.08)),'neck':(med(1.21,-.08,.08),med(1.27,-.09,.09)),'head':(med(1.27,-.09,.09),Vector((0,med(1.4,-.1,.1).y,1.5)))}
def limb(x,z,rad=.05):
    m=(np.hypot(p[:,0]-x,p[:,2]-z)<rad); q=p[m]; return Vector((x,(q[:,1].min()+q[:,1].max())/2,z))
sh,el,wr,ha=limb(.150,1.135),limb(.272,.985,.03),limb(.375,.80,.03),limb(.425,.665,.05)
hp,kn,an=med(.655,.02,.2),med(.41,.03,.2),med(.10,.05,.2)
toe=Vector((an.x+.005,p[(p[:,2]<.04)][:,1].min()+.02,.02))
for S,m in (('L',1),('R',-1)):
    f=lambda v:Vector((v.x*m,v.y,v.z))
    J['clav'+S]=(f(Vector((.03,sh.y,1.17))),f(sh)); J['arm'+S]=(f(sh),f(el)); J['fore'+S]=(f(el),f(wr)); J['hand'+S]=(f(wr),f(ha))
    J['thigh'+S]=(f(hp),f(kn)); J['shin'+S]=(f(kn),f(an)); J['foot'+S]=(f(an),f(toe))
par={'spine':'hips','chest':'spine','neck':'chest','head':'neck'}
for S in 'LR': par.update({'clav'+S:'chest','arm'+S:'clav'+S,'fore'+S:'arm'+S,'hand'+S:'fore'+S,'thigh'+S:'hips','shin'+S:'thigh'+S,'foot'+S:'shin'+S})
ad=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',ad); bpy.context.scene.collection.objects.link(rig); act(rig); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b) in J.items(): e=ad.edit_bones.new(n); e.head=a; e.tail=b; e.roll=0
for n,q in par.items(): ad.edit_bones[n].parent=ad.edit_bones[q]
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
un=sum(1 for v in o.data.vertices if sum(g.weight for g in v.groups)<.01); print('unweighted',un)
act(o); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all()
for im in bpy.data.images: 
    if im.size[0]>1024: im.scale(1024,1024)
mat=o.data.materials[0]; mat.name='wetsuit'
# ---------- 물옷 한 벌
W=dup(o,'mulot'); W.parent=rig; q=get(W); nrm=np.empty(len(q)*3); W.data.vertices.foreach_get('normal',nrm); nrm=nrm.reshape(-1,3)
z=q[:,2]; x=np.abs(q[:,0]); r=np.random.default_rng(3)
gi={g.name:g.index for g in W.vertex_groups}; wt=np.zeros((len(q),len(gi)))
for i,v in enumerate(W.data.vertices):
    for g in v.groups: wt[i,g.group]=g.weight
leg=sum(wt[:,gi[n+S]] for n in('thigh','shin','foot') for S in 'LR'); arm=sum(wt[:,gi[n+S]] for n in('arm','fore','hand') for S in 'LR'); trunk=1-np.clip(leg+arm,0,1)
short_end=.545
sleeve_end=wr.z+.035
fold=np.sin(q[:,0]*90+z*23)*.5+np.sin(q[:,1]*70-z*31)*.5
off=np.zeros(len(q))
sh_m=(z>short_end)&(z<.90)&(arm<.5)
off+=np.where(sh_m,(.012+.020*np.clip((z.clip(.545,.72)-.545)/.10,0,1)*np.clip((.80-z)/.1,.25,1))*(1+.30*fold),0)
off+=np.where((leg>.5)&(z<=short_end),-.007,0)              # 맨다리는 고무 두께만큼 가늘게
off+=np.where((arm>.5)&(z>sleeve_end),.004*(1+.8*fold),0)   # 물적삼 소매
off+=np.where((arm<=.5)&(z>=.90)&(z<1.19),.004*(1+.8*fold),0)
hd=(z>1.23); hood=hd&(q[:,1]>-.045); off+=np.where(hood&(z>1.36),.010+.004*np.sin(q[:,0]*60+z*50),0)
q2=q+nrm*off[:,None]; put(W,q2)
# 부위별 재질(면 단위)
def mk(n,c,rough,tex=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; return m
m2=mat.copy(); m2.name='mulot'; W.data.materials.clear(); W.data.materials.append(m2); W.data.polygons.foreach_set('material_index',[0]*len(W.data.polygons))
ca=W.data.color_attributes.new('wt','FLOAT_COLOR','POINT')
for i in range(len(q)): ca.data[i].color=(arm[i],leg[i],0,1)
pa=W.data.color_attributes.new('pp','FLOAT_COLOR','POINT')
for i in range(len(q)): pa.data[i].color=(q[i][0]+1,q[i][1]+1,q[i][2]+1,1)
nt=m2.node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; om=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
src=bs.inputs['Base Color'].links[0].from_node; nsrc=bs.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node
SZ=1024; ORG=np.array(src.image.pixels[:]).reshape(SZ,SZ,4); NRM=np.array(nsrc.image.pixels[:]).reshape(SZ,SZ,4)
em=nt.nodes.new('ShaderNodeEmission'); at=nt.nodes.new('ShaderNodeVertexColor'); nt.links.new(at.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],om.inputs[0]); tn=nt.nodes.new('ShaderNodeTexImage')
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; got={}
for nm in('wt','pp'):
    im=bpy.data.images.new('b_'+nm,SZ,SZ,float_buffer=True); im.colorspace_settings.name='Non-Color'; tn.image=im; nt.nodes.active=tn; at.layer_name=nm; act(W); bpy.ops.object.bake(type='EMIT',margin=6); got[nm]=np.array(im.pixels[:]).reshape(SZ,SZ,4)
for n in(em,at,tn): nt.nodes.remove(n)
nt.links.new(bs.outputs[0],om.inputs[0])
A,LG=got['wt'][...,0],got['wt'][...,1]; X,Y,Z=[got['pp'][...,i]-1 for i in range(3)]
ss=lambda v,a,b:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
rng=np.random.default_rng(5); no=rng.normal(0,1,(SZ,SZ)); wv=np.sin(X*900)*np.sin(Z*900)
g=lambda c:np.array(c,float)[None,None,:]
wr_=.5+.5*np.sin(X*70+Z*40+1.5*np.sin(Y*60+Z*25))
hm=(A>.5)&(Z<wr.z-.05)&(ORG[...,:3].sum(-1)>1.2); hc=np.median(ORG[hm][:,:3],0) if hm.sum()>50 else np.array([.72,.54,.43]); print('손살색',hc)
skin=g(hc*np.array([.90,.86,.82]))*(1+.03*no+.06*(wr_-.5))[...,None]*(1-.18*ss(Z,.30,.05))[...,None]
white=g((.80,.78,.72))*(1+.025*no+.05*wv+.10*(wr_-.5))[...,None]
black=g((.115,.115,.130))*(1+.10*no+.25*(wr_-.5))[...,None]
out=skin.copy(); mix=lambda a,b,m:a*(1-m[...,None])+b*m[...,None]
e=.0035
arm_m=ss(A,.35,.65)
hem=short_end+.006*np.sin(np.arctan2(Y,np.abs(X)-.1)*3)
body=mix(skin,black,ss(Z,hem-e,hem+e)*(1-ss(Z,.985-e,.985+e)))
top=ss(Z,.985-e,.985+e)*(1-ss(Z,1.185-e,1.185+e)); body=mix(body,white,top)
strap=top*(1-ss(np.abs(X-.085),.019,.022)); body=mix(body,black,strap)
seam=(np.abs(Z-.978)<.004)|(np.abs(Z-hem-.012)<.0015); body=np.where(seam[...,None],body*.7,body)
# 소매 끝은 팔 방향 좌표로 자른다
ad_=(wr-el).normalized(); alongw=(np.abs(X)-wr.x)*ad_.x+(Z-wr.z)*ad_.z
sl=mix(white,skin,ss(alongw,-.035-e,-.035+e)); sl=np.where((np.abs(alongw+.040)<.002)[...,None],sl*.8,sl); hand=ss(alongw,-.012,-.006)
sl=mix(sl,ORG[...,:3],hand*(ORG[...,:3].sum(-1)>.9))
out=mix(body,sl,arm_m)
maskd=np.hypot(X,Z-1.355); ismask=(1-ss(maskd,np.where(Z<1.325,.078,.086),np.where(Z<1.325,.082,.090)))*(1-ss(Y,-.088,-.080))*np.where(Z<1.297,1-ss(Y,-.121,-.115),1); face=(1-ss(np.abs(X),.055,.060))*(1-ss(Y,-.05,-.04))*(1-ss(Z,1.295,1.30))
hd_=ss(Z,1.215,1.222); out=mix(out,white,hd_*(1-np.clip(ismask+face,0,1)))
mk_=ORG[...,:3]*1.0; iron=(maskd>.066)&(ismask>.5); mk_=np.where(iron[...,None],g((.33,.30,.27)),mk_)
out=mix(out,mk_,hd_*np.clip(ismask,0,1)); fm_=hd_*face*(1-np.clip(ismask,0,1)); out=mix(out,np.where(ORG[...,:3].sum(-1,keepdims=True)>.75,ORG[...,:3],skin),fm_)
band=hd_*(np.abs(Z-1.362)<.0125)*(np.abs(X)>.070)*(Y<-.012)*(1-np.clip(ismask,0,1)); out=mix(out,g((.10,.095,.09)),band); knot=hd_*(np.abs(Z-1.405-.02*np.sin(X*30))<.004)*(1-np.clip(ismask,0,1)); out=mix(out,out*.72,knot)
im=bpy.data.images.new('mulot_col',SZ,SZ); P_=np.ones((SZ,SZ,4)); P_[...,:3]=np.clip(out,0,1); im.pixels[:]=P_.ravel(); im.pack(); src.image=im
# 살에는 고무 주름이 남지 않게 노멀을 눌러 준다
sk=np.clip((1-ss(Z,hem-e,hem+e))+arm_m*ss(alongw,-.035,-.03)*(1-hand),0,1)[...,None]; N2=NRM.copy(); N2[...,:3]=NRM[...,:3]*(1-.8*sk)+np.array([.5,.5,1])*.8*sk
im=bpy.data.images.new('mulot_nrm',SZ,SZ); im.colorspace_settings.name='Non-Color'; im.pixels[:]=N2.ravel(); im.pack(); nsrc.image=im
for l in list(bs.inputs['Roughness'].links): nt.links.remove(l)
for l in list(bs.inputs['Metallic'].links): nt.links.remove(l)
bs.inputs['Roughness'].default_value=.82; bs.inputs['Metallic'].default_value=0
for c_ in list(W.data.color_attributes): W.data.color_attributes.remove(c_)
exec(open('tools/face.py').read()); face_open(o,mat); face_open(W,m2)
# ---------- 오리발, 납 허리띠
fv=[];ff=[]
fm=bpy.data.meshes.new('fins'); 
prof=[(-.055,.040,.03),(.02,.048,.034),(.09,.055,.016),(.20,.075,.008),(.33,.090,.004),(.36,.080,.003)]
for m in (1,-1):
    b0=len(fv)
    for d,w,h in prof:
        for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)): fv.append((m*(toe.x+.10*max(d,0))+sx*w,an.y-.03-d,.028+sz*h))
    for k in range(len(prof)-1):
        for i in range(4): j=(i+1)%4; ff.append((b0+k*4+i,b0+k*4+j,b0+k*4+4+j,b0+k*4+4+i))
    ff+= [(b0+3,b0+2,b0+1,b0),tuple(b0+(len(prof)-1)*4+i for i in range(4))]
fm.from_pydata(fv,[],ff); fins=bpy.data.objects.new('fins',fm); bpy.context.scene.collection.objects.link(fins); fm.materials.append(mk('rubber',(.02,.022,.025),.5)); fins.parent=rig
act(fins); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
for S,m in(('L',1),('R',-1)): g=fins.vertex_groups.new(name='foot'+S); g.add([i for i,v in enumerate(fv) if v[0]*m>0],1,'REPLACE')
fins.modifiers.new('a','ARMATURE').object=rig
zb=.80; m_=(np.abs(p[:,2]-zb)<.035)&(np.abs(p[:,0])<.2); ring=p[m_]; cy=ring[:,1].mean(); bv=[];bf=[];bc=[]
K=40; Rr=[]
an_=np.arctan2(ring[:,1]-cy,ring[:,0]); rd=np.hypot(ring[:,0],ring[:,1]-cy)
for k in range(K):
    a=-math.pi+2*math.pi*k/K; d=np.abs((an_-a+math.pi)%(2*math.pi)-math.pi); Rr.append(np.interp(a,np.sort(an_),rd[np.argsort(an_)],period=2*math.pi) if not (d<.25).any() else rd[d<.25].max())
for k in range(K):
    a=-math.pi+2*math.pi*k/K; lead=(k%5)<3; t=.020 if lead else .007; h=.030 if lead else .018
    for rr_,zz in((Rr[k],zb-h),(Rr[k]+t,zb-h),(Rr[k]+t,zb+h),(Rr[k],zb+h)): bv.append((math.cos(a)*rr_,cy+math.sin(a)*rr_,zz))
for k in range(K):
    j=(k+1)%K
    for i in range(4): bf.append((k*4+i,j*4+i,j*4+(i+1)%4,k*4+(i+1)%4))
bm=bpy.data.meshes.new('belt'); bm.from_pydata(bv,[],bf); belt=bpy.data.objects.new('belt',bm); bpy.context.scene.collection.objects.link(belt); bm.materials.append(mk('lead',(.16,.17,.18),.55)); belt.parent=rig
g=belt.vertex_groups.new(name='hips'); g.add(range(len(bv)),.6,'REPLACE'); g=belt.vertex_groups.new(name='spine'); g.add(range(len(bv)),.4,'REPLACE'); belt.modifiers.new('a','ARMATURE').object=rig
# ---------- 동작: 뼈마다 '향할 방향'을 준다. 몸 기준 F=앞(-Y) U=위(+Z) L=+X
order=['hips','spine','chest','neck','head']+[n+S for S in 'LR' for n in('clav','arm','fore','hand','thigh','shin','foot')]
rest={n:ad.bones[n].matrix_local.to_quaternion() for n in order}; rdir={n:(ad.bones[n].tail_local-ad.bones[n].head_local).normalized() for n in order}
def key(fr,body,dirs,loc=(0,0,0)):
    """body: 몸 전체 회전(Quaternion), dirs: 몸 기준 방향"""
    W={}
    for n in order:
        pr=par.get(n); d=dirs.get(n)
        if d is None: rot=W[pr]@rest[pr].inverted()@rest[n] if pr else body@rest[n]
        else:
            t=(body@Vector(d)).normalized(); base=(W[pr]@rest[pr].inverted() if pr else body); cur=base@rdir[n]; rot=cur.rotation_difference(t)@base@rest[n]
        W[n]=rot
        loc_q=(rest[pr].inverted()@rest[n]).inverted()@(W[pr].inverted()@rot) if pr else rest[n].inverted()@rot
        pb=rig.pose.bones[n]; pb.rotation_mode='QUATERNION'
        if n in last and last[n].dot(loc_q)<0: loc_q=-loc_q
        last[n]=loc_q.copy(); pb.rotation_quaternion=loc_q; pb.keyframe_insert('rotation_quaternion',frame=fr)
    pb=rig.pose.bones['hips']; pb.location=rest['hips'].inverted()@Vector(loc); pb.keyframe_insert('location',frame=fr)
last={}
rig.animation_data_create(); bpy.context.scene.render.fps=30
def clip(name,secs,fn,n=16):
    global last; last={}; a=bpy.data.actions.new(name); rig.animation_data.action=a
    for i in range(n+1): t=i/n; key(t*secs*30,*fn(t))
    a.use_fake_user=True; tr=rig.animation_data.nla_tracks.new(); tr.name=name; st=tr.strips.new(name,0,a); rig.animation_data.action=None; tr.mute=True
S_=math.sin; C_=math.cos; T=2*math.pi
RX=lambda d:Quaternion((1,0,0),math.radians(d))
def legs(ph,amp=.38,base=(0,0,-1),bend=.35):
    d={}
    for S,m in(('L',0),('R',math.pi)):
        a=amp*S_(ph+m); k=bend*(1+S_(ph+m-1.3))*.5
        d['thigh'+S]=(.05 if S=='L' else -.05,-S_(a),-C_(a)); d['shin'+S]=(.03 if S=='L' else -.03,-S_(a-k),-C_(a-k)); d['foot'+S]=(0,-S_(a-k+.25),-C_(a-k+.25))
    return d
def lerp(a,b,t): return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def path(keys,t):
    t%=1; ks=sorted(keys); 
    for (t0,a),(t1,b) in zip(ks,ks[1:]):
        if t0<=t<=t1: u=(t-t0)/(t1-t0); return lerp(a,b,u*u*(3-2*u))
def swim(t): # 엎드려 앞으로. 팔은 천천히 한 번 젓고 다리는 네 번 찬다
    d=legs(T*4*t); 
    up=[(0,(.18,-.25,1)),(.35,(.95,-.25,.35)),(.55,(.75,-.35,-.6)),(.75,(.25,-.55,-.2)),(1,(.18,-.25,1))]
    lo=[(0,(.02,-.15,1)),(.35,(.7,-.5,.35)),(.55,(.15,-.45,-.85)),(.75,(-.2,-.5,.8)),(1,(.02,-.15,1))]
    for S,m in(('L',1),('R',-1)):
        a=path(up,t); b=path(lo,t); d['arm'+S]=(a[0]*m,a[1],a[2]); d['fore'+S]=(b[0]*m,b[1],b[2]); d['hand'+S]=(b[0]*m,b[1],b[2])
    d['neck']=(0,-.45,1); d['head']=(0,-.9,1); return RX(82),d,(0,0,.02*S_(T*t))
def flot(t): # 테왁에 두 팔을 얹고 떠 있기
    d=legs(T*t,.16,bend=.5)
    for S,m in(('L',1),('R',-1)): d['arm'+S]=(.35*m,-1,.12+.03*S_(T*t)); d['fore'+S]=(-.45*m,-1,.10); d['hand'+S]=(-.5*m,-.9,-.15)
    d['neck']=(0,-.15,1); d['head']=(.10*S_(T*t),-.12,1); return RX(16+2*S_(T*t)),d,(0,0,.02*S_(T*t))
def pry(t): # 거꾸로 기울어 한 손은 바위, 한 손은 빗창
    d=legs(T*2*t,.22,bend=.8); w=S_(T*3*t)
    d['armL']=(.35,-.75,.75); d['foreL']=(-.05,-.35,1); d['handL']=(-.05,-.7,.8)
    d['armR']=(-.35,-.85,.45+.10*w); d['foreR']=(.18+.12*w,-.65,.85); d['handR']=(.25+.25*w,-.7,.65)
    d['neck']=(0,-.5,1); d['head']=(0,-1,.75); return RX(118+2*w),d,(0,0,0)
def breathe(t): # 물 위에서 숨비소리
    k=math.exp(-((t-.22)/.13)**2); d=legs(T*t,.18,bend=.6)
    for S,m in(('L',1),('R',-1)): d['arm'+S]=(.55*m,-.75,-.25+.10*k); d['fore'+S]=(-.35*m,-1,.15); d['hand'+S]=(-.4*m,-1,0)
    d['spine']=(0,.05-.06*k,1); d['chest']=(0,.02+.12*k,1); d['neck']=(0,-.12+.30*k,1); d['head']=(0,-.10+.40*k,1); return RX(6),d,(0,0,.035*k)
def give(t): # 손에 든 것을 건넨다
    k=max(0,math.sin(math.pi*t))**.7; d=legs(T*t,.14,bend=.5)
    d['armR']=lerp((-.45,-.45,-.8),(-.12,-1,-.05),k); d['foreR']=lerp((.1,-.9,-.1),(.02,-1,.12),k); d['handR']=lerp((.1,-1,0),(0,-1,.05),k)
    d['armL']=(.5,-.55,-.55); d['foreL']=(-.3,-1,.05); d['handL']=(-.3,-1,0); d['neck']=(0,-.18,1); d['head']=(-.05*k,-.28,1); return RX(8+8*k),d,(0,0,.01*S_(T*t))
def rest_(t): # 가라앉지 않게 가만히 떠서 바라보기
    d=legs(T*t,.10,bend=.35)
    for S,m in(('L',1),('R',-1)): d['arm'+S]=(.7*m,-.3,-.75+.08*S_(T*t)); d['fore'+S]=(.35*m,-.85,-.35+.10*C_(T*t)); d['hand'+S]=(.3*m,-.9,-.25)
    d['neck']=(0,-.1,1); d['head']=(.08*S_(T*t),-.12,1); return RX(4),d,(0,0,.02*S_(T*t))
clip('swim',3.0,swim,32); clip('float',4.0,flot,12); clip('pry',2.0,pry,24); clip('breathe',3.5,breathe,18); clip('give',3.0,give,14); clip('idle',4.0,rest_,12)
for b in rig.pose.bones: b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0)
for tr in rig.animation_data.nla_tracks: tr.mute=False
export([rig,o,W,fins,belt],'diver.glb',export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=False,export_optimize_animation_size=True)
print('BONES',{n:tuple(round(c,3) for c in J[n][0]) for n in('hips','head','handR','handL','footL')})
