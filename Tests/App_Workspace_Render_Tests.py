"""Actual startup rendering for Browser, Package Manager and project-scoped Game Editor."""
from pathlib import Path
import tempfile,subprocess,json,shutil,os,struct,zlib,binascii,uuid
ROOT=Path(__file__).resolve().parent.parent
scripts=[]
try:
 with tempfile.TemporaryDirectory(prefix='App_Workspace_',dir=ROOT/'Tests') as temp:
  temp=Path(temp);project=temp/'Game_Project';(project/'Graphics/Sprites/Examples').mkdir(parents=True)
  (project/'App.json').write_text(json.dumps({'schema':'appeal.app.v1','id':'Fixture','name':'Fixture','type':'Game','entry':''}))
  for name in ['Transparent.png','Place_Holder_Tiles.png']:shutil.copyfile(ROOT/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples'/name,project/'Graphics/Sprites/Examples'/name)
  exe=temp/'Check.exe';deps=ROOT/'Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics/.deps/windows-x64';objects=[str(p) for p in (ROOT/'Obj/Windows').glob('*.o') if p.name!='main.o']
  subprocess.run(['g++','-std=c++17','-pthread','-ISource','-I'+str(deps/'include/SDL2'),'Tests/App_Workspace_Render_Tests.cpp',*objects,'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],cwd=ROOT,check=True)
  env=dict(os.environ,PATH=str(ROOT)+os.pathsep+os.environ.get('PATH',''),APPEAL_HOME=str(ROOT),APPEAL_DATA_FOLDER=str(temp/'User'),APPEAL_APPS_FOLDER=str(temp/'Library'))
  for name,var in [('Browser','Browser_Running'),('Package_Manager','PM_Open'),('Game_Editor','TE_Open')]:
   app=ROOT/'Apps/Utility'/name;manifest=json.loads((app/'App.json').read_text());main=app/manifest['entry'];script=main.parent/('Workspace_'+uuid.uuid4().hex+'.Appeal');scripts.append(script)
   body=main.read_text().replace(f'Loop While Var {var} == 1',f'Set_Var Render_Ticks 0\nLoop While Var Render_Ticks < 4').replace('    Graphics Update','    Graphics Update\n    Set_Var Render_Ticks (Add Var Render_Ticks 1)').replace('Graphics Close_All','')
   body=body.replace('Graphics Add_Full_Screen_Window Main 0','Graphics Add_Window Main "Workspace validation" 1200 900')
   if name=='Browser':body=body.replace('760 680','1200 900').replace('1000 800','1200 900')
   if name=='Package_Manager':body=body.replace('1000 800','1200 900')
   if name=='Game_Editor':body=body.replace('Set_Var TE_Open 1','Set_Var GE_Mode Game\nCall GE_Projects_Open\nSet_Var TE_Open 1')
   script.write_text(body);image=temp/(name+'.ppm')
   result=subprocess.run([str(exe),str(app),str(project),str(script),str(image)],cwd=ROOT,env=env,capture_output=True,text=True,timeout=40)
   assert result.returncode==0 and not result.stderr,(name,result.returncode,result.stdout,result.stderr)
   print(name+': '+result.stdout.strip())
   header=image.read_bytes().split(b'\n',3);width,height=map(int,header[1].split());data=header[3]
   def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',binascii.crc32(kind+value)&0xffffffff)
   rows=b''.join(b'\0'+data[y*width*3:(y+1)*width*3] for y in range(height));artifact=ROOT/'Tests/Artifacts'/(name+'_Workspace.png');artifact.parent.mkdir(exist_ok=True)
   artifact.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
finally:
 for script in scripts:script.unlink(missing_ok=True)
