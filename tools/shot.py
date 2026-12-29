# 빠른 미리보기: python tools/shot.py out.jpg file.glb [clip:t:show1+show2:yaw ...]
import bpy,sys,os,math
from mathutils import Vector
out,f=sys.argv[1:3]; specs=sys.argv[3:] or ['::' ]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.64,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.lights.new('l','SUN'); l.energy=3; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.7,.3,.4); sc.collection.objects.link(lo)
n=len(specs)
for i,s in enumerate(specs):
    cl,t,show,yaw=(s.split(':')+['','','',''])[:4]
    b4=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); new=set(bpy.data.objects)-b4
    root=bpy.data.objects.new('r',None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None:o.parent=root
        if show and o.type=='MESH' and o.name.split('.')[0] not in show.split('+'): o.hide_render=True
        if o.type=='ARMATURE':
            for tr in o.animation_data.nla_tracks: tr.mute=True
            a=[a for a in bpy.data.actions if a.name.split('.')[0].split('_')[0]==cl]
            if a:
                o.animation_data.action=a[-1]
                if a[-1].slots: o.animation_data.action_slot=a[-1].slots[0]
                # 같은 이름 복제본마다 자기 동작
            else: o.data.pose_position='REST'
    root.location=(i*1.75,0,0); root.rotation_euler=(0,0,math.radians(float(yaw or 0)))
    # 시간은 모두 같은 프레임이므로 동작 시작점을 밀어 맞춘다
    for o in new:
        if o.type=='ARMATURE' and o.animation_data.action:
            for tr in o.animation_data.nla_tracks: tr.mute=True
            ac=o.animation_data.action.copy(); o.animation_data.action=ac
            if ac.slots: o.animation_data.action_slot=ac.slots[0]
            r=ac.frame_range; off=100-(r[0]+float(t or 0)*(r[1]-r[0]))
            for ly in ac.layers:
                for st in ly.strips:
                    for bag in st.channelbags:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points: k.co.x+=off
sc.frame_set(100)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=max(1.75*n,1.9*1.6); co=bpy.data.objects.new('c',c); co.location=((n-1)*.875,-8,.8+1.2); co.rotation_euler=(math.radians(81.5),0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x=min(2000,max(700,360*n)); sc.render.resolution_y=int(sc.render.resolution_x*1.95/c.ortho_scale); sc.view_settings.view_transform='AgX'
sc.render.image_settings.file_format='JPEG'; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
