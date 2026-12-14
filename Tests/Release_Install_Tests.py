"""Install the built component/app archives into a clean runtime and load every plugin."""
from pathlib import Path
import json,subprocess,tempfile,shutil,os,sys
ROOT=Path(__file__).resolve().parent.parent
release=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'Dist/Project_Resource_Release'
release=release.resolve()
records=json.loads((release/'Packages.json').read_text())['packages']
with tempfile.TemporaryDirectory(prefix='Release_Install_',dir=ROOT/'Tests') as temp:
 temp=Path(temp);engine=temp/'Appeal';shutil.copytree(release/'Staging/Appeal',engine)
 env=dict(os.environ,APPEAL_HOME=str(engine),APPEAL_DATA_FOLDER=str(temp/'User'),APPEAL_APPS_FOLDER=str(temp/'Library'))
 exe=engine/'Appeal.exe'
 def run(*args,ok=True):
  result=subprocess.run([str(exe),*map(str,args)],cwd=temp,env=env,capture_output=True,text=True,timeout=45)
  assert (result.returncode==0)==ok,(args,result.stdout,result.stderr)
  if ok:assert not result.stderr,(args,result.stdout,result.stderr)
  return result
 components=[r for r in records if r['kind'] in ['Module','Plugin']]
 for record in components:
  print('Installing '+record['id'],flush=True)
  manifest=json.loads((release/'Staging'/record['id']/'Package.json').read_text())
  target=engine/'Modules'/record['id'] if record['kind']=='Module' else engine/'Plugins'/manifest['module']/record['id']
  exists=target.exists();result=run('--install',release/record['archive'],ok=not exists)
  if exists:assert 'already installed' in result.stderr,result.stderr
  assert (target/(record['id']+'.dll')).is_file()
  if record['kind']=='Module' and manifest.get('examples'):assert (engine/'Resources/Examples'/manifest['examples']).is_dir()
 # Every installed standard plugin is loaded using only the installed runtime.
 for record in [r for r in components if r['kind']=='Plugin']:
  print('Loading '+record['id'],flush=True)
  data=json.loads((release/'Staging'/record['id']/'Package.json').read_text());module=data['module']
  script=temp/'Probe.Appeal';body=f'Add_Dynamic_Module {module} {record["id"]}\n'
  if module=='Graphics':body+='Print (Graphics Sprite_Info Examples/Transparent.png 64 64 0 1 Empty)\n'
  if module=='Storage':body+='Storage Open_Memory Probe\nStorage Execute_SQL "CREATE TABLE Probe (Name TEXT PRIMARY KEY);"\nStorage Close Probe\n'
  if module=='World':body+='World Create Probe\nWorld Close_Scene Probe\n'
  if module=='Mechanics':body+='Mechanics Select Probe\nMechanics Walk\n'
  script.write_text(body+'Print PLUGIN_LOADED\nDone\n')
  result=run(script);assert 'PLUGIN_LOADED' in result.stdout and 'Error:' not in result.stdout,(record['id'],result.stdout)
 # Install a real editor app, then launch its core against a game project.
 editor=next(r for r in records if r['kind']=='App' and r['id']=='Game_Editor');result=run('--install',release/editor['archive']);editor_path=Path(result.stdout.strip())
 assert json.loads((editor_path/'App.json').read_text())['id']=='Game_Editor'
 project=Path(run('--new','Game','Release Fixture').stdout.strip());assert (project/'App.json').exists()
 entry=editor_path/'Appeal/Utilities/Game_Editor/Main.Appeal';bounded=entry.with_name('Release_Check.Appeal')
 body=entry.read_text().replace('Loop While Var TE_Open == 1','Set_Var Check_Ticks 0\nLoop While Var Check_Ticks < 2').replace('    Graphics Update','    Graphics Update\n    Set_Var Check_Ticks (Add Var Check_Ticks 1)')
 body=body.replace('Graphics Add_Full_Screen_Window Main 0','Graphics Add_Window Main "Installed editor check" 1200 800');bounded.write_text(body)
 run(editor_path,'--project',project,'--entry',bounded.relative_to(editor_path).as_posix())
 assert (project/'Storage/Tile_Editor.appealdb').is_file()
 print(f'RELEASE_INSTALL_TESTS_PASSED: {len([r for r in components if r["kind"]=="Module"])} modules, {len([r for r in components if r["kind"]=="Plugin"])} plugins; installed editor opened a separate project.')
