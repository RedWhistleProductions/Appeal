"""Verify the portable Linux runtime and installed native plugin behavior."""
import pathlib,sys,json,subprocess,os,tempfile,tarfile
release=pathlib.Path(sys.argv[1]).resolve();records=json.loads((release/'Packages.json').read_text())['packages']
archive=release/next(r['archive'] for r in records if r['kind']=='Runtime')
with tempfile.TemporaryDirectory(prefix='appeal-linux-release-') as temporary:
 temp=pathlib.Path(temporary)
 with tarfile.open(archive) as package:package.extractall(temp)
 engine=next(temp.glob('Appeal-*'));exe=engine/'Appeal'
 env=dict(os.environ,APPEAL_HOME=str(engine),APPEAL_DATA_FOLDER=str(temp/'User'),APPEAL_APPS_FOLDER=str(temp/'Library'),SDL_AUDIODRIVER='dummy',LIBGL_ALWAYS_SOFTWARE='1')
 def run(*args):
  r=subprocess.run([str(exe),*map(str,args)],env=env,cwd=temp,text=True,capture_output=True,timeout=45)
  assert r.returncode==0,(args,r.stdout,r.stderr)
  assert not r.stderr,(args,r.stdout,r.stderr)
  return r.stdout
 assert 'Appeal' in run('--help')
 for binary in [exe,*engine.glob('Modules/*/*.so'),*engine.glob('Plugins/*/*/*.so')]:
  result=subprocess.run(['ldd',str(binary)],capture_output=True,text=True)
  assert 'not found' not in result.stdout,(binary,result.stdout)
 plugins=[r for r in records if r['kind']=='Plugin']
 for record in plugins:
  data=json.loads((release/'Staging'/record['id']/'Package.json').read_text());module=data['module']
  body=f'Add_Dynamic_Module {module} {record["id"]}\n'
  if module=='Storage':body+='Storage Open_Memory Probe\nStorage Execute_SQL "CREATE TABLE Probe (Name TEXT);"\nStorage Close Probe\n'
  if module=='World':body+='World Create Probe\nWorld Close_Scene Probe\n'
  if module=='Graphics':body+='Graphics Add_Window Main "Linux release check" 320 240\nGraphics Update\n'
  script=temp/'Probe.Appeal';script.write_text(body+'Print PLUGIN_LOADED\nDone\n')
  assert 'PLUGIN_LOADED' in run(script),record['id']
  print('LOADED '+record['id'],flush=True)
 # Real editor launch, bounded to two frames under Xvfb.
 editor=next(r for r in records if r['kind']=='App' and r['id']=='Game_Editor')
 editor_path=pathlib.Path(run('--install',release/editor['archive']).strip())
 project=pathlib.Path(run('--new','Game','Linux Release Fixture').strip())
 entry=editor_path/'Appeal/Utilities/Game_Editor/Main.Appeal';bounded=entry.with_name('Release_Check.Appeal')
 body=entry.read_text().replace('Loop While Var TE_Open == 1','Set_Var Check_Ticks 0\nLoop While Var Check_Ticks < 2').replace('    Graphics Update','    Graphics Update\n    Set_Var Check_Ticks (Add Var Check_Ticks 1)').replace('Graphics Add_Full_Screen_Window Main 0','Graphics Add_Window Main "Installed Linux editor" 1200 800')
 bounded.write_text(body);run(editor_path,'--project',project,'--entry',bounded.relative_to(editor_path).as_posix())
 assert (project/'Storage/Tile_Editor.appealdb').exists()
 print(f'LINUX_RELEASE_INSTALL_PASSED: {len(plugins)} plugins, real graphics contexts, editor project',flush=True)

