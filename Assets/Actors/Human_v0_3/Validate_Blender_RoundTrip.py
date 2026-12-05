"""Verify a Blender save/export/import round trip without replacing source GLBs.
Windows Store alias is used unless --blender supplies another executable.
"""
from pathlib import Path
import argparse,subprocess,tempfile,os,time,json,struct,zlib,shutil,hashlib
asset=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--blender',type=Path,default=Path(os.environ.get('LOCALAPPDATA',''))/'Microsoft/WindowsApps/blender-launcher.exe')
args=parser.parse_args()
def glb(path):
 raw=path.read_bytes();size=struct.unpack_from('<I',raw,12)[0];return json.loads(raw[20:20+size])
def bone_parents(doc):
 parents={child:i for i,node in enumerate(doc['nodes']) for child in node.get('children',[])};joints=set(doc['skins'][0]['joints']);out={}
 for joint in joints:
  p=parents.get(joint)
  while p is not None and p not in joints:p=parents.get(p)
  out[doc['nodes'][joint]['name']]=doc['nodes'][p]['name'] if p is not None else None
 return out
def png_rgb(path):
 raw=path.read_bytes();i=8;chunks=[];width=height=0
 while i<len(raw):
  size=struct.unpack_from('>I',raw,i)[0];tag=raw[i+4:i+8];data=raw[i+8:i+8+size];i+=12+size
  if tag==b'IHDR':width,height=struct.unpack_from('>II',data)
  elif tag==b'IDAT':chunks.append(data)
 filtered=zlib.decompress(b''.join(chunks));stride=width*3+1
 assert all(filtered[y*stride]==0 for y in range(height)),'Expected unfiltered RGB preview'
 return width,height,b''.join(filtered[y*stride+1:(y+1)*stride] for y in range(height))
with tempfile.TemporaryDirectory(prefix='Appeal_Blender_Roundtrip_') as temp:
 temp=Path(temp);exports=temp/'Exports';exports.mkdir()
 subprocess.run([str(args.blender),'--background','--python',str(asset/'Export_From_Blender.py'),'--',str(asset),str(exports)],check=True,timeout=30)
 # The Store alias can return before its Blender child finishes.
 deadline=time.monotonic()+60
 while not (exports/'Blender_RoundTrip_Report.json').exists():
  if (exports/'error.txt').exists():raise RuntimeError((exports/'error.txt').read_text())
  if time.monotonic()>deadline:raise TimeoutError('Blender did not finish the verification exports')
  time.sleep(.25)
 structure=[]
 for name in ['Male_v0_3.glb','Female_v0_3.glb']:
  original=glb(asset/'Exports'/name);exported=glb(exports/name)
  assert bone_parents(original)==bone_parents(exported),'Joint name/parent contract changed'
  assert [m['name'] for m in original['materials']]==[m['name'] for m in exported['materials']],'Material slots changed'
  assert {a['name'] for a in original['animations']}=={a['name'] for a in exported['animations']},'Clip names changed'
  assert original['meshes'][0]['extras']['targetNames']==exported['meshes'][0]['extras']['targetNames'],'Morph names changed'
  structure.append({'file':name,'joint_hierarchy':'preserved','material_slots':'preserved','clips':'preserved','morphs':'preserved','sha256':hashlib.sha256((exports/name).read_bytes()).hexdigest()})
 previews=temp/'Previews'
 subprocess.run([os.sys.executable,str(asset/'Preview_In_Appeal.py'),'--exports',str(exports),'--output',str(previews)],check=True,timeout=60)
 comparison=[]
 for view in ['Front','ThreeQuarter','Side','Wave','Walk_InPlace','Hand_Detail_Open','Hand_Detail_Closed']:
  wa,ha,a=png_rgb(asset/'Previews'/(view+'.png'));wb,hb,b=png_rgb(previews/(view+'.png'));assert (wa,ha)==(wb,hb)
  mean=sum(abs(x-y) for x,y in zip(a,b))/len(a);assert mean<1.0,'Unexpected rendered round-trip difference: '+view
  comparison.append({'view':view,'mean_absolute_RGB_byte_difference':mean})
 out=asset/'Validation/Blender_RoundTrip';out.mkdir(parents=True,exist_ok=True)
 for path in exports.iterdir():shutil.copy2(path,out/path.name)
 shutil.copytree(previews,out/'Previews',dirs_exist_ok=True)
 report={'status':'passed','scope':'Existing native .blend to temporary Blender GLB to hardened Appeal importer/render/record/decode; original source GLBs untouched','structure':structure,'preview_comparison':comparison,'default_window_capture':'Not validated by this retained-framebuffer test'}
 (out/'RoundTrip_Validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print('BLENDER_TO_APPEAL_ROUNDTRIP_PASSED')
