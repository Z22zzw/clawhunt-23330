"""Standalone, read-only Blender audit. It never saves a modified scene."""
from pathlib import Path
import bpy, sys, json, hashlib, math, collections
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
model=ROOT/'Reference'/'Manta.blend'
def digest():return hashlib.sha256(model.read_bytes()).hexdigest()
before=digest()
assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
S=bpy.context.scene
O=S.objects
obj=lambda prefix:[o for o in O if o.name.startswith(prefix)]
mods=collections.Counter(m.type for o in O for m in o.modifiers)
cameras=sorted(o.name for o in O if o.type=='CAMERA')
mats=[m for m in bpy.data.materials if m.users>0]
assert cameras==['Cover','Plan','Trim'] and S.camera.name=='Cover'
assert all(m.use_nodes and any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].is_linked for n in m.node_tree.nodes) for m in mats)
assert len([o for o in O if o.type=='MESH'])==125 and mods['BEVEL']==mods['WEIGHTED_NORMAL']==93
assert len(mats)==10 and len(obj('Decorative petal'))==24
assert not bpy.data.libraries and not bpy.data.actions and not bpy.data.armatures
assert not [i.name for i in bpy.data.images if i.source in {'FILE','TILED','SEQUENCE','MOVIE'} and not i.packed_file]
assert all(o.active_material is not None for o in O if o.type=='MESH')
tabs=obj('FoldTab_')
assert len(tabs)==4 and all(len(t.constraints)==1 and t.constraints[0].type=='LIMIT_ROTATION' for t in tabs)
def positions():
 bpy.context.view_layer.update()
 return [next(c for c in t.children if c.name.startswith('Rosette')).matrix_world.translation.copy() for t in tabs]
orig=positions()
test={}
for k,t in enumerate(tabs):
 old=t.rotation_euler.z
 t.rotation_euler.z=old+.30
 dif=[round((a-b).length,6) for a,b in zip(positions(),orig)]
 assert dif[k]>.4 and max(dif[:k]+dif[k+1:])<1e-5
 t.rotation_euler.z=old
 err=max((a-b).length for a,b in zip(positions(),orig))
 assert err<1e-5
 test[t.name]={'relative_translation':dif,'restored_max_error':err}
panels=obj('Accent panel')
assert len(panels)==4
coral=bpy.data.materials['Vermilion enamel'];teal=bpy.data.materials['Pool green']
original={x:x.active_material for x in panels}
assert list(original.values()).count(coral)==list(original.values()).count(teal)==2
for x,m in original.items():x.active_material=teal if m==coral else coral
assert all(x.active_material!=m for x,m in original.items())
for x,m in original.items():x.active_material=m
assert digest()==before
report={'source_sha256':before,'blender':bpy.app.version_string,'objects':len(O),'mesh_count':sum(o.type=='MESH' for o in O),'materials':len(mats),'cameras':cameras,'live_modifiers':dict(mods),'missing_images':[],'libraries':0,'display_pose_only':test,'reversible_material_edits':len(panels),'source_unchanged':True}
out=ROOT/'Evidence';out.mkdir(exist_ok=True)
(out/'audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
