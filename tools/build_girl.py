# 소녀: 해녀 원본(Meshy)을 뼈마다 다시 빚어 마르고 긴 열다섯 살 몸으로. 얼굴 주름을 지우고 두건 밑으로 묶은 머리를 단다
src=open('tools/build_diver.py').read(); A_,rest0=src.split('# ---------- 물옷 한 벌'); B_='# ---------- 오리발'+rest0.split('# ---------- 오리발')[1]
exec(A_); exec(open('tools/face.py').read())
P0=get(o); FO=True; names=list(J); gi={g.name:g.index for g in o.vertex_groups}; wt=np.zeros((len(P0),len(names)))
inv={gi[n]:i for i,n in enumerate(names) if n in gi}
for i,v in enumerate(o.data.vertices):
    for g in v.groups:
        if g.group in inv: wt[i,inv[g.group]]=g.weight
wt/=np.maximum(wt.sum(1,keepdims=True),1e-6)
old={n:(np.array(a),np.array(b)) for n,(a,b) in J.items()}
def mv(v,x=None,z=None): return np.array([x if x is not None else v[0],v[1],z if z is not None else v[2]])
# 새 뼈대: 다리를 길게, 어깨와 골반을 좁게, 팔을 조금 길게, 머리를 작게
N={}; hips=mv(old['hips'][0],z=.755); sp=mv(old['spine'][0],z=.875); ch=mv(old['chest'][0],z=1.03); nk=mv(old['neck'][0],z=1.215); hd=mv(old['head'][0],z=1.281); top=mv(old['head'][1],z=1.281+.23*.86)
N.update(hips=(hips,sp),spine=(sp,ch),chest=(ch,nk),neck=(nk,hd),head=(hd,top))
for S,m in(('L',1),('R',-1)):
    sh=np.array([.126*m,old['armL'][0][1],1.165]); e0,e1=old['armL']; f1=old['foreL'][1]; h1=old['handL'][1]
    da=(e1-e0)*[m,1,1]; df=(f1-e1)*[m,1,1]; dh=(h1-f1)*[m,1,1]; el=sh+da*1.06; wr_=el+df*1.10; ha_=wr_+dh*.98
    hp=np.array([.068*m,old['thighL'][0][1],.715]); kn=np.array([.072*m,old['thighL'][1][1],.41]); an_=np.array([.070*m,old['shinL'][1][1],.085]); t0=old['footL'][1]-old['shinL'][1]; to=an_+t0*[m*.6,.92,.80]
    N['clav'+S]=(np.array([.025*m,sh[1],1.19]),sh); N['arm'+S]=(sh,el); N['fore'+S]=(el,wr_); N['hand'+S]=(wr_,ha_); N['thigh'+S]=(hp,kn); N['shin'+S]=(kn,an_); N['foot'+S]=(an_,to)
# 목표 굵기(반지름 m): 팔다리는 뼈를 따라, 몸통은 가로와 앞뒤 따로
RT={'arm':[(-.2,.040),(0,.038),(.4,.0335),(1,.030)],'fore':[(0,.031),(.25,.0335),(1,.0225)],'hand':[(0,.0225),(1,.026)],'thigh':[(-.15,.074),(0,.071),(.45,.058),(1,.0445)],'shin':[(0,.0445),(.3,.047),(1,.030)],'foot':[(0,.030),(1,.030)]}
TX=[(.62,.128),(.72,.136),(.80,.126),(.90,.098),(.97,.100),(1.06,.116),(1.13,.134),(1.19,.124),(1.225,.062),(1.25,.054),(1.31,.054)]; TY=[(.62,.080),(.72,.088),(.80,.080),(.90,.068),(1.00,.076),(1.08,.083),(1.16,.072),(1.22,.058),(1.25,.055),(1.31,.056)]
I=lambda t,tb:np.interp(t,[a for a,_ in tb],[b for _,b in tb]); trunk=['hips','spine','chest','neck']; out=np.zeros_like(P0)
zmap=lambda z:np.interp(z,[0]+[old[n][0][2] for n in trunk]+[old['head'][0][2]],[0]+[N[n][0][2] for n in trunk]+[N['head'][0][2]])
# 원래 몸통 폭
ar=wt[:,[names.index(n+S) for n in('arm','fore','hand') for S in 'LR']].sum(1); zb_=np.linspace(.60,1.30,36); ex=[];ey=[];cy_=[]
for z in zb_:
    q=P0[(ar<.35)&(np.abs(P0[:,2]-z)<.018)&(np.abs(P0[:,0])<.21)]
    ex.append(np.percentile(np.abs(q[:,0]),97)); a,b=np.percentile(q[:,1],[2,98]); ey.append((b-a)/2); cy_.append((a+b)/2)
sm=lambda a:np.convolve(np.pad(a,2,mode='edge'),np.ones(5)/5,'valid'); ex,ey,cy_=map(sm,(ex,ey,cy_)); print('원래 폭',[(round(z,2),round(a,3),round(b,3)) for z,a,b in zip(zb_[::5],ex[::5],ey[::5])])
def bone(n,p):
    a,b=old[n]; a2,b2=N[n]; u=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a); t=((p-a)@u)/L; rad=p-a-np.outer(t*L,u); u2=(b2-a2)/np.linalg.norm(b2-a2); L2=np.linalg.norm(b2-a2)
    k=n[:-1]
    if n in trunk:
        z=p[:,2]; z2=zmap(z); q=np.empty_like(p); q[:,0]=p[:,0]*I(z2,TX)/np.interp(z,zb_,ex); q[:,1]=np.interp(z,zb_,cy_)*.9+(p[:,1]-np.interp(z,zb_,cy_))*I(z2,TY)/np.interp(z,zb_,ey); q[:,2]=z2; return q
    if n=='head': return a2+(p-a)*[.86,.86,(b2-a2)[2]/(b-a)[2]]
    if k=='clav': return a2+(p-a)*[(sh_x/old['armL'][0][0]),.74,.92]
    d=np.linalg.norm(rad,axis=1); w=wt[:,names.index(n)]; bs=np.linspace(-.2,1.2,15); pr=[]
    for c in bs: mm=(w>.5)&(np.abs(t-c)<.09); pr.append(np.median(d[mm]) if mm.sum()>6 else np.nan)
    pr=np.array(pr); ok=~np.isnan(pr); s=I(t,RT[k])/np.interp(t,bs[ok],pr[ok]); s=np.clip(s,.45,1.1)
    R=Vector(u).rotation_difference(Vector(u2)).to_matrix(); return a2+np.outer(t*L2,u2)+(rad*s[:,None])@np.array(R).T
sh_x=.126
for i,n in enumerate(names):
    m_=wt[:,i]>0
    if m_.any(): out[m_]+=wt[m_,i][:,None]*bone(n,P0)[m_]
put(o,out)
# 접힌 자리 고르기: 몸통과 어깨만
act(o); vg=o.vertex_groups.new(name='sm'); hw=wt[:,names.index('head')]+wt[:,names.index('handL')]+wt[:,names.index('handR')]
for i in range(len(out)):
    if hw[i]<.02: vg.add([i],.8,'REPLACE')
md=o.modifiers.new('s','SMOOTH'); md.factor=.5; md.iterations=10; md.vertex_group='sm'
bpy.ops.object.modifier_move_to_index(modifier='s',index=0); bpy.ops.object.modifier_apply(modifier='s'); o.vertex_groups.remove(o.vertex_groups['sm'])
p=get(o)
act(rig); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b) in N.items(): e=ad.edit_bones[n]; e.head=Vector(a); e.tail=Vector(b); e.roll=0
# 머리 묶음 뼈 셋: 목 뒤에서 등을 따라
back=p[(np.abs(p[:,2]-1.255)<.02)&(np.abs(p[:,0])<.04)][:,1].max(); hz=[(back-.004,1.262),(back+.050,1.215),(back+.066,1.09),(back+.060,.93)]
for i in range(3): e=ad.edit_bones.new(f'hair{i}'); e.head=Vector((0,*hz[i])); e.tail=Vector((0,*hz[i+1])); e.roll=0; e.parent=ad.edit_bones['neck' if i==0 else f'hair{i-1}']
bpy.ops.object.mode_set(mode='OBJECT')
J={n:(Vector(a),Vector(b)) for n,(a,b) in N.items()}; an=J['shinL'][1]; toe=J['footL'][1]
# 얼굴과 손 주름 지우기: 살 자리만 부드럽게, 결 지도는 평평하게
from scipy import ndimage as nd
bs_=[n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; ci=bs_.inputs['Base Color'].links[0].from_node.image; ni=bs_.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node.image
S0=ci.size[0]; C=np.array(ci.pixels[:]).reshape(S0,S0,4); skin=(C[...,:3].sum(-1)>.95)&(C[...,0]-C[...,2]>.08); lab,k=nd.label(skin); szs=nd.sum(skin,lab,range(1,k+1)); skin=np.isin(lab,1+np.nonzero(szs>400)[0]); skin=nd.binary_closing(skin,iterations=9)
lum=C[...,:3].sum(-1); good=skin&(lum>np.percentile(lum[skin],45)); w=nd.gaussian_filter(good*1.,16); base=np.stack([nd.gaussian_filter(C[...,i]*good,16)/np.maximum(w,1e-4) for i in range(3)],-1); f=nd.gaussian_filter(skin*1.,1.5)[...,None]; C[...,:3]=C[...,:3]*(1-f*.93)+base*f*.93
im=bpy.data.images.new('girl_col',S0,S0); im.pixels[:]=np.clip(C,0,1).ravel(); im.pack(); bs_.inputs['Base Color'].links[0].from_node.image=im
S1=ni.size[0]; NN=np.array(ni.pixels[:]).reshape(S1,S1,4); f1=f if S1==S0 else nd.zoom(f[...,0],S1/S0,order=1)[...,None]; NN[...,:3]=NN[...,:3]*(1-.9*f1)+np.array([.5,.5,1])*.9*f1
im=bpy.data.images.new('girl_nrm',S1,S1); im.colorspace_settings.name='Non-Color'; im.pixels[:]=NN.ravel(); im.pack(); bs_.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node.image=im
PQ=get(o); put(o,P0); face_open(o,mat,True); put(o,PQ)
def mk(n,c,rough,tex=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; return m
# 묶은 머리: 가는 다발 여럿
hv=[];hf=[];hwt=[]; r=np.random.default_rng(6); line=np.array([(0,*q) for q in hz])
def at(s): return np.array([np.interp(s,[0,.22,.6,1],line[:,i]) for i in range(3)])
for k in range(46):
    a=r.uniform(0,6.28); d0=.019*math.sqrt(r.uniform(.02,1)); sp_=1+.9*r.uniform(0,1); ln=r.uniform(.78,1.08); ph=r.uniform(0,6.28); b0=len(hv); K=11
    for i in range(K):
        s=i/(K-1)*ln; c=at(min(s,1))+[0,0,-.12*max(0,s-1)]; tie=1-.55*math.exp(-((s-.09)/.05)**2); fat=.0068*(1-s/ln)**.5*(1 if i else .7)+.0006; o_=np.array([math.cos(a)*d0*tie*(1+sp_*s*.8)+.006*s*math.sin(5*s+ph),math.sin(a)*d0*tie*(1+sp_*s*.5),0])
        for j in range(5): b_=j*1.2566; hv.append(c+o_+[math.cos(b_)*fat,math.sin(b_)*fat,0]); hwt.append(s)
    for i in range(K-1):
        for j in range(5): hf.append((b0+i*5+j,b0+i*5+(j+1)%5,b0+i*5+5+(j+1)%5,b0+i*5+5+j))
hm=bpy.data.meshes.new('hair'); hm.from_pydata([tuple(v) for v in hv],[],hf); hair=bpy.data.objects.new('hair',hm); bpy.context.scene.collection.objects.link(hair); hm.materials.append(mk('hair',(.022,.016,.013),.38)); hair.parent=rig
act(hair); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
for i,(lo_,hi_) in enumerate([(-1,.22),(.22,.6),(.6,2)]):
    g=hair.vertex_groups.new(name=f'hair{i}')
    for v,s in enumerate(hwt):
        q=min(np.clip((s-lo_)/.16+.5,0,1) if i else 1,np.clip((hi_-s)/.16+.5,0,1) if i<2 else 1)
        if q>0: g.add([v],float(q),'REPLACE')
hair.modifiers.new('a','ARMATURE').object=rig
B_=B_.replace('zb=.80','zb=.845').replace("[rig,o,W,fins,belt],'diver.glb'","[rig,o,hair,fins,belt],'girl.glb'").replace('t=.020 if lead else .007; h=.030 if lead else .018','t=.016 if lead else .006; h=.022 if lead else .014').replace('(-.055,.040,.03),(.02,.048,.034)','(-.055,.034,.026),(.02,.041,.029)')
B_=B_.replace("for S,m in(('L',1),('R',-1)): g=fins","act(fins); sd=fins.modifiers.new('s','SUBSURF'); sd.levels=2; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth(); fv=[tuple(v.co) for v in fins.data.vertices]\nfor S,m in(('L',1),('R',-1)): g=fins")
exec(B_)
