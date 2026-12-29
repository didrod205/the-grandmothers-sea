# 바위: 재질을 떼고(현무암은 세계 좌표로 입힌다) 멀리서 쓸 단순판(rockN_lo)을 함께 넣는다
import bpy,os
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath('assets/build/rocks.glb'))
L=[o for o in bpy.context.scene.objects if o.type=='MESH']; print([(o.name,o.parent.name if o.parent else None,len(o.data.polygons)) for o in L]); out=list(bpy.context.scene.objects)
for o in L:
    o.data.materials.clear()
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    c=o.copy(); c.data=o.data.copy(); n=o.name.split('.')[0] if o.name.startswith('rock') else o.parent.name; c.name=n+'_lo'; bpy.context.scene.collection.objects.link(c); out.append(c)
    bpy.context.view_layer.objects.active=c; m=c.modifiers.new('d','DECIMATE'); m.ratio=.17 if len(o.data.polygons)>600 else .4; bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); print(c.name,len(c.data.polygons))
bpy.ops.export_scene.gltf(filepath=os.path.abspath('assets/build/rocks2.glb'),export_materials='NONE')
