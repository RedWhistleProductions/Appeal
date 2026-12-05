from pathlib import Path
import bpy,sys,json,traceback
args=sys.argv[sys.argv.index('--')+1:];asset=Path(args[0]);out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
report=[]
try:
 for name in ['Male_v0_2','Female_v0_2']:
  bpy.ops.wm.open_mainfile(filepath=str(asset/'Native'/(name+'.blend')))
  properties=bpy.ops.export_scene.gltf.get_rna_type().properties
  options={'filepath':str(out/(name+'.glb')),'export_format':'GLB'}
  if 'export_animation_mode' in properties:
   modes=[x.identifier for x in properties['export_animation_mode'].enum_items]
   if 'ACTIONS' in modes:options['export_animation_mode']='ACTIONS'
  result=bpy.ops.export_scene.gltf(**options)
  assert 'FINISHED' in result
  report.append({'source':name+'.blend','export':name+'.glb','blender':bpy.app.version_string,'options':{k:(Path(v).name if k=='filepath' else v) for k,v in options.items()},'actions':[a.name for a in bpy.data.actions]})
 (out/'Blender_RoundTrip_Report.json').write_text(json.dumps(report,indent=2))
except Exception:
 (out/'error.txt').write_text(traceback.format_exc());raise
