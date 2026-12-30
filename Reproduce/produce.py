"""One commission per invocation. Runs in Colab's Python kernel, Blender isolated per stage."""
import os,sys,json,shutil,subprocess as sp,hashlib,zipfile,time,datetime,fcntl
from pathlib import Path
from PIL import Image,ImageStat
from bootstrap import prepare,ready,digest,SHA,URL
BASE=Path(__file__).resolve().parent
JOB=BASE.parent/sys.argv[1]
PID=JOB.name
assert PID in ('23330','23551') and sys.platform=='linux' and Path('/content') in JOB.parents
STAGE=sys.argv[2]
assert STAGE in ('preview','finish')
MANTA=PID=='23330'
E=JOB/'Evidence';E.mkdir(exist_ok=True)
R=JOB/'Reference';R.mkdir(exist_ok=True)
LOG=E/'run';LOG.mkdir(exist_ok=True)
MODEL=JOB/('Reference/Manta.blend' if MANTA else 'main.blend')
def save(f,d):f.write_text(json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
def read(f):return json.loads(f.read_text(encoding='utf8'))
def assert_picture(f,size):
 with Image.open(f) as im:
  im.load()
  assert im.size==tuple(size)
  stat=ImageStat.Stat(im.convert('RGB'))
  assert max(stat.stddev)>8 and 10<max(stat.mean) and min(stat.mean)<248, str(f)
def run(script,label,*args):
 cmd=[exe,'-b','--factory-startup','--disable-autoexec','--offline-mode','-t','2','--python-exit-code','37','-P',str(script),'--',*args]
 env={**os.environ,'GT_HOME':str(JOB),'BLENDER_USER_CONFIG':str(JOB.parent/'config'),'PYTHONDONTWRITEBYTECODE':'1'}
 log=LOG/(label+'.txt')
 print('BEGIN',PID,label,flush=True)
 with log.open('w') as f:
  result=sp.run(cmd,cwd=JOB,env=env,stdout=f,stderr=sp.STDOUT,timeout=4200)
 if result.returncode:
  print(log.read_text(errors='replace')[-3400:]);raise RuntimeError(label+' failed')
 print('DONE',label,flush=True)
def render(label):
 run(BASE/'render.py',label,label)
 meta=read(E/(label+'-device.json'))
 assert meta['model_sha256']==digest(MODEL) and not meta['cpu_enabled']
 for row in meta['frames']:
  pic=JOB/row['file']
  assert digest(pic)==row['sha256']
  assert_picture(pic,row['dimensions'])
 assert len({r['sha256'] for r in meta['frames']})>=min(20,len(meta['frames']))
 return meta
def video():
 dest=E/'Flex.mp4'
 sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-framerate','24','-start_number','1','-i',str(JOB/'motion/%04d.png'),'-frames:v','61','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',str(dest)],check=True)
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=width,height,codec_name,avg_frame_rate,nb_read_frames,duration','-of','json',str(dest)]))['streams']
 assert len(meta)==1 and meta[0]['codec_name']=='h264' and meta[0]['avg_frame_rate']=='24/1' and int(meta[0]['nb_read_frames'])==61
 sp.run(['ffmpeg','-nostdin','-xerror','-v','error','-threads','2','-i',str(dest),'-f','null','-'],check=True)
 save(E/'video.json',dict(stream=meta[0],fully_decoded=True,sha256=digest(dest)))
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
with Path('/content/gt-render.lock').open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 gpu=ready()
 entry=JOB.parent/'proof.json'
 src={str(f.relative_to(JOB.parent)):digest(f) for d in (BASE,JOB) for f in d.rglob('*.py')}
 with (LOG/(STAGE+'-gpu.csv')).open('w') as fout:
  monitor=sp.Popen(['nvidia-smi','--query-gpu=timestamp,name,driver_version,memory.used,utilization.gpu','--format=csv','-l','1'],stdout=fout)
  try:
   if STAGE=='preview':
    exe=prepare()
    run(JOB/('Verify/project.py' if MANTA else 'build.py'),'build')
    assert MODEL.is_file()
    before=digest(MODEL)
    run(JOB/('Verify/verify.py' if MANTA else 'check.py'),'check')
    assert before==digest(MODEL)
    info=read(E/'audit.json' if MANTA else JOB/'check.json')
    print('CHECK',str(info)[:1100],flush=True)
    data=render('proof')
    save(entry,dict(gpu=gpu,executable=exe,exe_sha256=digest(exe),model_sha256=before,src=src,verified_at=stamp()))
    print('REVIEW PREVIEW',PID,flush=True)
   else:
    proof=read(entry);exe=proof['executable']
    assert digest(exe)==proof['exe_sha256'] and digest(MODEL)==proof['model_sha256'] and proof['src']==src
    meta=render('stills')
    if not MANTA:render('movie');video()
    assert digest(MODEL)==proof['model_sha256']
  finally:
   monitor.terminate();monitor.wait()
 if STAGE=='finish':
  save(E/'toolchain.json',dict(verified=proof,finished=stamp(),source=URL,blender_archive_sha256=SHA,device=gpu))
  shutil.copytree(BASE,JOB/'Reproduce',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
  export={x.relative_to(JOB).as_posix():x for x in JOB.rglob('*') if x.is_file() and not {'motion','preview','__pycache__'}.intersection(x.relative_to(JOB).parts) and x.name!='Delivery.json' and not x.name.endswith('.blend1')}
  assert len([k for k in export if k.endswith('.blend')])==1
  save(JOB/'Delivery.json',dict(state='CANDIDATE_REQUIRES_HUMAN_REVIEW',id=PID,gpu=gpu,model=MODEL.name,sha256=digest(MODEL),backend=meta['backend'],artifacts={k:dict(bytes=v.stat().st_size,sha256=digest(v)) for k,v in export.items()}))
  out=JOB.parent/(PID+'-review.zip')
  with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
   for k,v in export.items():z.write(v,k)
   z.write(JOB/'Delivery.json','Delivery.json')
  with zipfile.ZipFile(out) as z:assert z.testzip() is None
  print('REVIEW ZIP',out,digest(out))
