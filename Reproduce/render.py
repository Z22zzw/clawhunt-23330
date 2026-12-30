"""Executed only by the verified Linux Blender in a Google Colab T4 session."""
import bpy,sys,os,hashlib,json,time,subprocess
from pathlib import Path
job=Path(os.environ['GT_HOME'])
pid=job.name
assert pid in ('23330','23551') and sys.platform=='linux' and Path('/content') in job.parents
stage=sys.argv[-1]
assert stage in ['proof','stills','movie']
model=job/('Reference/Manta.blend' if pid=='23330' else 'main.blend')
e=job/'Evidence';e.mkdir(exist_ok=True)
assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False,use_scripts=False)
sc=bpy.context.scene
pr=bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX','CUDA'):
 try:
  pr.compute_device_type=kind
  pr.refresh_devices()
  for d in pr.devices:d.use=d.type==kind and 'T4' in d.name.upper()
  active=[d.name for d in pr.devices if d.use]
  if len(active)==1:break
 except (ValueError,TypeError,RuntimeError):continue
else:raise RuntimeError('Cycles cannot see an NVIDIA T4')
assert not any(d.use for d in pr.devices if d.type=='CPU')
sc.render.engine='CYCLES';sc.cycles.device='GPU'
sc.cycles.use_adaptive_sampling=True;sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8'
sc.render.use_persistent_data=True
cam=sorted([o.name for o in sc.objects if o.type=='CAMERA' and o.name.startswith('CAM_')]) if pid=='23551' else ['Cover','Plan','Trim']
assert 2<=len(cam)<=6,cam
if pid=='23551':assert sc.frame_start==1 and sc.frame_end>=61
rec=dict(version=bpy.app.version_string,model=model.name,model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),backend=kind,enabled=active,cpu_enabled=False,scene_device=sc.cycles.device,frames=[])
def shot(name,frame,relative,size,samples):
 sc.frame_set(frame);sc.camera=bpy.data.objects[name]
 sc.render.resolution_x,sc.render.resolution_y=size
 sc.cycles.samples=samples
 sc.cycles.adaptive_threshold=.018 if samples>=48 else .055
 out=job/relative;out.parent.mkdir(parents=True,exist_ok=True)
 sc.render.filepath=str(out)
 start=time.monotonic()
 assert 'FINISHED' in bpy.ops.render.render(write_still=True)
 assert out.is_file() and out.stat().st_size>3000
 rec['frames'].append(dict(file=relative,frame=frame,camera=name,dimensions=size,samples=samples,seconds=round(time.monotonic()-start,3),sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
 print('RENDERED',relative,kind,active,flush=True)
if stage=='movie':
 assert pid=='23551'
 for i in range(1,62):shot(cam[0],i,'motion/%04d.png'%i,(864,1080),24)
else:
 for n,name in enumerate(cam[:5],1):
  if pid=='23551':size=(640,800) if stage=='proof' else (1536,1920)
  else:size=(800,600) if stage=='proof' else (1920,1440)
  frame=31 if pid=='23551' else 1
  shot(name,frame,('preview/' if stage=='proof' else 'Evidence/')+('%02d-'%n)+name+'.png',size,10 if stage=='proof' else 80)
if stage=='proof' and pid=='23551':shot(cam[0],1,'preview/00-rest.png',(640,800),10)
assert rec['model_sha256']==hashlib.sha256(model.read_bytes()).hexdigest()
(e/(stage+'-device.json')).write_text(json.dumps(rec,indent=2))
print('T4_RENDER_COMPLETE',pid,kind,active,stage)
