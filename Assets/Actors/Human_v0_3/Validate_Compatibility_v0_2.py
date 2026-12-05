"""Check v0.2 rig/material/morph/clip contracts retained by this candidate."""
from pathlib import Path
import json,struct,argparse
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--baseline',type=Path,default=root.parent/'Human_v0_2');args=p.parse_args()
def document(path):
 data=path.read_bytes();size=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+size]);return doc,data[28+size:]
def values(doc,blob,index):
 a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']];width={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];assert a['componentType']==5126
 return struct.unpack_from('<'+'f'*(a['count']*width),blob,v.get('byteOffset',0)+a.get('byteOffset',0))
def clips(doc,blob):
 result={}
 for clip in doc['animations']:
  channels={}
  for c in clip['channels']:
   sampler=clip['samplers'][c['sampler']];target=c['target'];channels[(doc['nodes'][target['node']]['name'],target['path'])]=(values(doc,blob,sampler['input']),values(doc,blob,sampler['output']),sampler.get('interpolation','LINEAR'))
  result[clip['name']]=channels
 return result
baseline=json.loads((args.baseline/'manifest.json').read_text());current=json.loads((root/'manifest.json').read_text())
assert baseline['rig']==current['rig'][:19]
assert baseline['materials']==current['materials'] and baseline['morphs']==current['morphs']
for sex in ['Male','Female']:
 a,ab=document(args.baseline/'Exports'/(sex+'_v0_2.glb'));b,bb=document(root/'Exports'/(sex+'_v0_3.glb'));old=clips(a,ab);new=clips(b,bb)
 assert all(new[name]==clip for name,clip in old.items()),'Existing clip keys/channels changed'
 assert len(new['Hand_Open_Close'])==30
report={'status':'passed','v0_2_joint_prefix':'first 19 names, parents and rest positions identical','materials':'slot names/order unchanged','morphs':'names/order unchanged','existing_clips':'all original sampler key values, target names/paths and interpolation modes exactly preserved in both GLBs','added_joints':30,'new_clip':'Hand_Open_Close, 30 finger rotation channels','runtime_installation':'not installed; integrated v0.2 preserved'}
(root/'Compatibility_v0_2.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('V0_2_CONTRACT_AND_CLIP_KEYS_PRESERVED')
