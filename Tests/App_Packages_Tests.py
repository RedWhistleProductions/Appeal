"""App-root isolation, ZIP/TAR loading, persistent saves and transactional local installs."""
from pathlib import Path
import json,os,subprocess,tempfile,zipfile,tarfile,io
ROOT=Path(__file__).resolve().parent.parent;EXE=ROOT/'Appeal.exe'
with tempfile.TemporaryDirectory(prefix='App_Packages_',dir=ROOT/'Tests') as temp:
 root=Path(temp);env=dict(os.environ,APPEAL_HOME=str(ROOT),APPEAL_DATA_FOLDER=str(root/'User'),APPEAL_APPS_FOLDER=str(root/'Library'))
 def run(*args,ok=True,input=None,config=None):
  result=subprocess.run([str(EXE),*map(str,args)],cwd=root,env=config or env,capture_output=True,text=True,input=input,timeout=30)
  assert (result.returncode==0)==ok,(args,result.stdout,result.stderr)
  if ok:assert not result.stderr,result.stderr
  return result.stdout.strip().splitlines()
 app=root/'My Project';(app/'Appeal').mkdir(parents=True)
 manifest={'schema':'appeal.app.v1','id':'Demo','name':'Demo','type':'Game','entry':'Appeal/Main.Appeal'}
 (app/'App.json').write_text(json.dumps(manifest));(app/'marker.txt').write_text('PROJECT_LOCAL')
 (root/'marker.txt').write_text('WRONG_WORKING_DIRECTORY')
 (root/'Helper.Appeal').write_text('Set_Var Code_From_App 0\nReturn\n')
 (app/'Appeal/Helper.Appeal').write_text('Set_Var Code_From_App 1\nReturn\n')
 (app/'Appeal/Main.Appeal').write_text('''Run Helper
If Var Code_From_App == 0 { Print WRONG_CODE_ROOT }
Add_Dynamic_Module Files Appeal_Standard_Files
Add_Dynamic_Module Storage Appeal_SQLite_Storage
Files Read_All marker.txt
Set_Var_Global Marker Files.File.Last_Read_All
Print Var Marker
Storage Open State
Storage Use State
Storage Execute_SQL "CREATE TABLE IF NOT EXISTS Counts (Name TEXT PRIMARY KEY,Value INTEGER); INSERT INTO Counts VALUES('Launch',1) ON CONFLICT(Name) DO UPDATE SET Value=Value+1;"
Print (Storage Get_Field Counts Name Launch Value)
Storage Close State
Done
''')
 assert run(app)==['PROJECT_LOCAL','1']
 (app/'Dev_Docs').mkdir();(app/'Dev_Docs/Private.csv').write_text('local planning')
 archive=root/'Demo.zip';run('--package',app,archive)
 with zipfile.ZipFile(archive) as check:assert not any('Dev_Docs/' in name for name in check.namelist())
 assert run(archive)==['PROJECT_LOCAL','2'];assert run(archive)==['PROJECT_LOCAL','3']
 installed=Path(run('--install',archive)[0]);assert installed==root/'Library/Game/Demo'
 assert run(installed)==['PROJECT_LOCAL','4']
 run('--install',archive,ok=False);assert (installed/'marker.txt').read_text()=='PROJECT_LOCAL'
 # Updating an archive cache does not replace this app's persistent Storage.
 (app/'marker.txt').write_text('UPDATED');second=root/'Demo-v2.zip';run('--package',app,second)
 assert run(second)==['UPDATED','5']
 tar=root/'Demo.tar'
 with tarfile.open(tar,'w') as out:
  for file in app.rglob('*'):
   if file.is_file():out.add(file,arcname='Wrapper/'+file.relative_to(app).as_posix())
 assert run(tar)==['UPDATED','6']
 # Unsafe archives/entry points fail before writing outside the cache.
 for name,path in [('Traversal','../Escaped.txt'),('Absolute','/Escaped.txt')]:
  bad=root/(name+'.zip')
  with zipfile.ZipFile(bad,'w') as out:out.writestr(path,'NO')
  run(bad,ok=False)
 assert not (root/'User/Escaped.txt').exists() and not (root/'Escaped.txt').exists()
 manifest['entry']='../Outside.Appeal';(app/'App.json').write_text(json.dumps(manifest));run(app,ok=False)
 created=Path(run('--new','Game','New Game')[0]);assert created==root/'Library/Game/New_Game'
 assert (created/'App.json').is_file() and not (created/'Appeal/Main.Appeal').exists()
 assert (created/'Graphics/Sprites/Examples/Transparent.png').is_file()
 run('--new','Game','New Game',ok=False)
 # Component installs copy that module's independent examples with it.
 component=root/'Component';component.mkdir();(component/'Appeal_Module_Demo.dll').write_bytes(b'fixture-not-executed')
 (component/'Package.json').write_text(json.dumps({'schema':'appeal.package.v1','id':'Appeal_Module_Demo','type':'Module','examples':'Demo_Examples'}))
 (component/'Demo_Examples/Documentation').mkdir(parents=True);(component/'Demo_Examples/Documentation/Guide.txt').write_text('LOCAL_EXAMPLE')
 engine=root/'Engine';engine.mkdir();local=dict(env,APPEAL_HOME=str(engine));run('--install',component,config=local)
 assert (engine/'Modules/Appeal_Module_Demo/Appeal_Module_Demo.dll').is_file()
 assert (engine/'Resources/Examples/Demo_Examples/Documentation/Guide.txt').read_text()=='LOCAL_EXAMPLE'
 run('--install',component,config=local,ok=False)
 # Text selection shares the same app-folder traversal contract.
 output=run('--browse',root,input='quit\n');assert any('cd <number/path>' in line for line in output)
 # Conventional entry works with omitted/empty entry and without a manifest.
 conventional=root/'Conventional';(conventional/'Appeal/World/Generation').mkdir(parents=True)
 (conventional/'Appeal/Main.Appeal').write_text('Run World/Generation/Setup\nPrint Var Nested_Result\nDone\n')
 (conventional/'Appeal/World/Generation/Setup.Appeal').write_text('Set_Var Nested_Result APP_SUBFOLDER\nReturn\n')
 (conventional/'Main.Appeal').write_text('Print WRONG_ROOT_ENTRY\nDone\n')
 conventional_manifest={'schema':'appeal.app.v1','id':'Conventional','type':'Game'}
 for entry in [None,'']:
  data=dict(conventional_manifest)
  if entry is not None:data['entry']=entry
  (conventional/'App.json').write_text(json.dumps(data))
  assert run(conventional)==['APP_SUBFOLDER']
  default_archive=root/('Default-'+str(entry)+'.ZIP');run('--package',conventional,default_archive)
  assert run(default_archive)==['APP_SUBFOLDER']
 (conventional/'App.json').unlink()
 assert run(conventional)==['APP_SUBFOLDER']
 assert run(conventional/'Appeal/World/Generation/Setup.Appeal')==[]
 simple=root/'Conventional.zip';run('--package',conventional,simple)
 assert run(simple)==['APP_SUBFOLDER']
 wrapped=root/'Wrapped.zip'
 with zipfile.ZipFile(wrapped,'w') as out:
  for file in conventional.rglob('*'):
   if file.is_file():out.write(file,'Outer/'+file.relative_to(conventional).as_posix())
 assert run(wrapped)==['APP_SUBFOLDER']
 installed_simple=Path(run('--install',simple)[0])
 assert installed_simple==root/'Library/Other/Conventional'
 assert run(installed_simple)==['APP_SUBFOLDER']
 assert json.loads((installed_simple/'App.json').read_text())['entry']=='Appeal/Main.Appeal'
 compiled=conventional/'Appeal/Main.AppealC'
 run('--compile',conventional,compiled)
 assert run(compiled)==['APP_SUBFOLDER']
 # An explicit nested entry takes precedence and is not silently repaired.
 conventional_manifest['entry']='Appeal/World/Generation/Setup.Appeal'
 (conventional/'App.json').write_text(json.dumps(conventional_manifest))
 assert run(conventional)==[]
 conventional_manifest['entry']='Appeal/Missing.Appeal'
 (conventional/'App.json').write_text(json.dumps(conventional_manifest))
 run(conventional,ok=False)
 # Never substitute a root-level Main when Appeal/Main is missing.
 missing=root/'Missing';missing.mkdir();(missing/'Main.Appeal').write_text('Print WRONG\nDone\n')
 run(missing,ok=False)
 print('APP_PACKAGES_TESTS_PASSED')
