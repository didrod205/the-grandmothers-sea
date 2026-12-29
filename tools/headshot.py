# 머리 가까이: python tools/headshot.py out.jpg file.glb ...  (각 파일 옆, 비스듬히, 앞)
import bpy,sys,os,math
from mathutils import Vector
out=sys.argv[1]; fs=sys.argv[2:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.64,.68,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('l','SUN'); l.energy=3; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(.7,.3,.4); sc.collection.objects.link(lo); i=0
for f in fs:
  for yaw in(90,40,0):
    b4=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); new=set(bpy.data.objects)-b4; root=bpy.data.objects.new('r',None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None:o.parent=root
        if o.name.startswith('mulot' if i<3 or 'girl' in f else ('wetsuit','fins','belt')): o.hide_render=True
        if o.type=='ARMATURE':
            for tr in o.animation_data.nla_tracks: tr.mute=True
            o.animation_data.action=None; o.data.pose_position='REST'
    root.location=(i*.5,0,0); root.rotation_euler=(0,0,math.radians(yaw)); i+=1
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=.5*i; co=bpy.data.objects.new('c',c); co.location=((i-1)*.25,-5,1.30); co.rotation_euler=(math.radians(90),0,0); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.resolution_x=300*i; sc.render.resolution_y=320; sc.view_settings.view_transform='AgX'
sc.render.image_settings.file_format='JPEG'; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
