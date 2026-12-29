# 두건 앞을 넓혀 볼과 턱 살이 옆에서도 보이게 한다. 원래 자세 좌표를 질감 칸마다 구워 자리로 칠한다. young 이면 주름 없이
def face_open(o,mat,young=False):
    from scipy import ndimage as nd
    nt=mat.node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; om=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; ci=bs.inputs['Base Color'].links[0].from_node; ni=bs.inputs['Normal'].links[0].from_node.inputs['Color'].links[0].from_node; S=ci.image.size[0]
    q=get(o); ca=o.data.color_attributes.new('pp','FLOAT_COLOR','POINT')
    for i in range(len(q)): ca.data[i].color=(q[i][0]+1,q[i][1]+1,q[i][2]+1,1)
    em=nt.nodes.new('ShaderNodeEmission'); at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='pp'; tn=nt.nodes.new('ShaderNodeTexImage'); nt.links.new(at.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],om.inputs[0]); im=bpy.data.images.new('pp',S,S,float_buffer=True); im.colorspace_settings.name='Non-Color'; tn.image=im; nt.nodes.active=tn
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; act(o); bpy.ops.object.bake(type='EMIT',margin=6); G=np.array(im.pixels[:]).reshape(S,S,4)
    for n in(em,at,tn): nt.nodes.remove(n)
    nt.links.new(bs.outputs[0],om.inputs[0]); o.data.color_attributes.remove(o.data.color_attributes['pp'])
    ok=G[...,:3].sum(-1)>.5; X,Y,Z=[G[...,i]-1 for i in range(3)]; C=np.array(ci.image.pixels[:]).reshape(S,S,4); s=lambda v,a,b:np.clip((v-a)/(b-a),0,1)
    r=np.hypot(X,Z-1.355); yb=np.interp(Z,[1.236,1.25,1.27,1.30,1.325],[-.070,-.046,-.028,-.018,-.016]); wob=.002*np.sin(Z*160)
    m=ok*s(yb+wob-Y,-.0015,.0015)*s(Z,1.238,1.242)*s(1.335-Z,-.001,.001)*s(r,.080,.083)
    sk0=(C[...,:3].sum(-1)>1.0)&(C[...,0]-C[...,2]>.10)&ok&(Z>1.24)&(Z<1.33)&(Y<-.05); base=np.median(C[sk0][:,:3],0); print('살색',base,sk0.sum(),'새로',(m>.5).sum())
    rng=np.random.default_rng(2); no=nd.gaussian_filter(rng.normal(0,1,(S,S)),2.5)*2.2; orig=sk0.astype(float); orig=nd.gaussian_filter(nd.binary_opening(sk0,iterations=1)*1.,1.2)
    # 볼은 조금 붉게, 턱 밑은 조금 어둡게
    ch=np.exp(-((np.abs(X)-.055)**2+(Z-1.285)**2)/.0006); new=base*(1+.03*no[...,None])*(1-np.array([.0,.10,.12])*ch[...,None])*(1-.28*s(1.262-Z,0,.02))[...,None]*(1-.22*s(.012-(yb-Y),0,.012))[...,None]
    if young: new=new*np.array([1.02,1.0,.98]); keep=orig*.12
    else: keep=orig*.85
    lip=np.exp(-((X/.021)**4+((Z-1.283)/.0062)**2))*(Y<-.085); new=new*(1-lip[...,None]*np.array([.10,.34,.32])*(1.0 if young else .3))
    k=(m*(1-keep))[...,None]; C[...,:3]=C[...,:3]*(1-k)+np.clip(new,0,1)*k
    if young: C[...,:3]*=1-(ok*(1-m)*lip)[...,None]*np.array([.12,.36,.34])
    # 두건 가장자리 박음선
    ed=ok*np.exp(-((yb+wob-Y+.003)/.0022)**2)*s(Z,1.236,1.24)*s(1.33-Z,0,.002)*s(r,.080,.083); C[...,:3]*=(1-.6*ed*(1-m))[...,None]
    a=bpy.data.images.new('face_col',S,S); a.pixels[:]=np.clip(C,0,1).ravel(); a.pack(); ci.image=a
    S1=ni.image.size[0]; N_=np.array(ni.image.pixels[:]).reshape(S1,S1,4); mm=(m if S1==S else nd.zoom(m,S1/S,order=1))[...,None]*(.93 if young else .55); N_[...,:3]=N_[...,:3]*(1-mm)+np.array([.5,.5,1])*mm
    b=bpy.data.images.new('face_nrm',S1,S1); b.colorspace_settings.name='Non-Color'; b.pixels[:]=N_.ravel(); b.pack(); ni.image=b
