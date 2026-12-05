"""Validate the exported originals and verify byte-reproducible generation."""
from pathlib import Path
import json,struct,math,tempfile,hashlib
import Generate_Humans as source
root=Path(__file__).resolve().parent
manifest=json.loads((root/'manifest.json').read_text())
assert len(manifest['rig'])==49 and len({x['name'] for x in manifest['rig']})==49
reports=[]
with tempfile.TemporaryDirectory(prefix='Appeal_Human_Rebuild_') as folder:
 for item,female in zip(manifest['assets'],[False,True]):
  path=root/item['file'];data=path.read_bytes();magic,version,length=struct.unpack_from('<III',data)
  assert (magic,version,length)==(0x46546c67,2,len(data));size,kind=struct.unpack_from('<II',data,12);assert kind==0x4e4f534a
  doc=json.loads(data[20:20+size]);bs,bk=struct.unpack_from('<II',data,20+size);assert bk==0x004e4942;blob=data[28+size:28+size+bs]
  def accessor(index):
   a=doc['accessors'][index];view=doc['bufferViews'][a['bufferView']];width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];fmt={5126:'f',5123:'H'}[a['componentType']];start=view.get('byteOffset',0)+a.get('byteOffset',0);n=width*a['count'];values=struct.unpack_from('<'+fmt*n,blob,start);assert all(math.isfinite(v) for v in values);return [values[i:i+width] for i in range(0,n,width)]
  for i in range(len(doc['accessors'])):accessor(i)
  assert len(doc['skins'][0]['joints'])==49 and len(doc['materials'])==8
  triangles=0;blended=0
  for p in doc['meshes'][0]['primitives']:
   attributes=p['attributes'];pos=accessor(attributes['POSITION']);weights=accessor(attributes['WEIGHTS_0']);joints=accessor(attributes['JOINTS_0']);normals=accessor(attributes['NORMAL']);indices=accessor(p['indices']);assert len(indices)%3==0;triangles+=len(indices)//3
   assert all(0<=i[0]<len(pos) for i in indices)
   for w,j,n in zip(weights,joints,normals):
    assert all(v>=0 for v in w) and abs(sum(w)-1)<1e-5;assert all(0<=v<49 for v in j);assert abs(sum(v*v for v in n)-1)<1e-4;blended+=sum(v>0 for v in w)>1
   assert len(p['targets'])==3
   for t in p['targets']:assert len(accessor(t['POSITION']))==len(pos) and len(accessor(t['NORMAL']))==len(pos)
  assert triangles==item['triangles'] and blended>250
  assert {a['name'] for a in doc['animations']}=={'Idle','Wave','Walk_InPlace','Hand_Open_Close'}
  rebuilt=Path(folder);source.build(rebuilt,female);assert (rebuilt/item['file']).read_bytes()==data,'Non-reproducible GLB'
  reports.append({'file':item['file'],'sha256':hashlib.sha256(data).hexdigest(),'triangles':triangles,'blended_exported_vertices':blended,'validation':'structure, finite data, topology, normalized weights/normals, morph counts, clip names and deterministic rebuild passed'})
report={'asset_version':'Human_v0_3','structural_checks':reports,'native_runtime_checks':'See Previews/Runtime_Validation.json and Validation/Blender_RoundTrip/RoundTrip_Validation.json for separately recorded runtime checks. This structural runner does not rerun them.','blender_export':'See Native/Blender_Validation.json for separately recorded native save/reopen checks. This structural runner does not invoke Blender.'}
(root/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
