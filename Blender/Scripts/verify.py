from pathlib import Path
import bpy as b
import json
P=Path(__file__).resolve().parents[2]
folder=P/'UnrealEngine/FBX'
data={}
def inspect(n):
 objs=list(b.context.scene.objects)
 meshes=[o for o in objs if o.type=='MESH']
 arm=[o for o in objs if o.type=='ARMATURE']
 assert len(arm)==1
 weights=[sum(g.weight for g in v.groups) for o in meshes for v in o.data.vertices]
 zs=[(o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices]
 data[n]=dict(parts=len(meshes),bones=len(arm[0].data.bones),height_m=max(zs)-min(zs),unweighted=sum(w<.001 for w in weights),vertices=len(weights),triangles_before_modifiers=sum(len(f.vertices)-2 for o in meshes for f in o.data.polygons),bound=sum(o.find_armature()!=None for o in meshes))
 print(n,data[n],flush=True)
for n in ['High_Poly','Cherifa_Messaadi']:
 b.ops.wm.open_mainfile(filepath=str(P/f'Blender/{n}.blend'));inspect(n)
def read():
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.fbx(filepath=str(folder/'Cherifa_Study.fbx'))
read();inspect('FBX')
b.ops.object.select_all(action='DESELECT')
for o in b.context.scene.objects:
 if o.type=='MESH':
  o.select_set(True)
  if 'Messaadi' in o.name:b.context.view_layer.objects.active=o
b.ops.object.join()
o=b.context.object
b.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
b.ops.object.vertex_group_normalize_all(lock_active=False)
o.data.update()
for i,target in enumerate([130000,65000,30000,12500]):
 o.name='CM_LOD'+str(i)
 tris=sum(len(f.vertices)-2 for f in o.data.polygons)
 if tris>target:
  md=o.modifiers.new('Reduce','DECIMATE');md.ratio=target/tris;md.use_collapse_triangulate=True
  b.ops.object.modifier_move_to_index(modifier=md.name,index=0)
  b.ops.object.modifier_apply(modifier=md.name)
  b.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
  b.ops.object.vertex_group_normalize_all(lock_active=False)
 b.ops.export_scene.fbx(filepath=str(folder/f'LOD{i}.fbx'),object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,axis_forward='-Y',axis_up='Z')
for i in range(4):
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.fbx(filepath=str(folder/f'LOD{i}.fbx'));inspect('LOD'+str(i))
(P/'UnrealEngine/SkeletalMesh/Checks.json').write_text(json.dumps(data,indent=2))

