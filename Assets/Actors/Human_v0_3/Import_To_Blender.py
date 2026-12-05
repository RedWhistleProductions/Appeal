from pathlib import Path
import bpy,sys,json,traceback
args=sys.argv[sys.argv.index('--')+1:]
assets=Path(args[0]);out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
results=[]
try:
 for name in ['Male_v0_3','Female_v0_3']:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=str(assets/'Exports'/(name+'.glb')))
  rigs=[o for o in bpy.data.objects if o.type=='ARMATURE']
  meshes=[o for o in bpy.data.objects if o.type=='MESH']
  assert len(rigs)==1 and len(rigs[0].data.bones)==49 and meshes
  assert len(bpy.data.actions)==4
  morphs={k.name for o in meshes if o.data.shape_keys for k in o.data.shape_keys.key_blocks}
  assert {'Body_Build','Shoulder_Width','Head_Width'}.issubset(morphs)
  path=out/(name+'.blend')
  bpy.ops.wm.save_as_mainfile(filepath=str(path))
  bpy.ops.wm.open_mainfile(filepath=str(path))
  assert len([o for o in bpy.data.objects if o.type=='ARMATURE'])==1
  result={'file':path.name,'blender_version':bpy.app.version_string,'bones':len(next(o for o in bpy.data.objects if o.type=='ARMATURE').data.bones),'mesh_objects':len([o for o in bpy.data.objects if o.type=='MESH']),'materials':len(bpy.data.materials),'actions':[a.name for a in bpy.data.actions],'shape_keys':sorted(morphs),'saved_and_reopened':True}
  results.append(result)
 (out/'Blender_Validation.json').write_text(json.dumps(results,indent=2))
except Exception:
 (out/'Blender_Error.txt').write_text(traceback.format_exc());raise
