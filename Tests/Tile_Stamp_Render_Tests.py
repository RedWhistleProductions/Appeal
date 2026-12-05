"""Actual trade building previews and stamp placement using SDL clicks on both renderers."""
from pathlib import Path
import subprocess,tempfile,shutil,uuid,os,struct,zlib,binascii
root=Path(__file__).resolve().parent.parent;base='Utilities/Game_Editor/Level_Editor_2D/Tile_Editor'
scripts=[root/'Apps/Utility/Game_Editor/Appeal'/base/('Stamp_Render_'+uuid.uuid4().hex+'.Appeal') for _ in range(2)]
try:
 with tempfile.TemporaryDirectory(prefix='Stamp_Render_',dir=root/'Tests') as temp:
  folder=Path(temp)/'Apps/Game/Moved_App';target=folder/'Graphics/Sprites/Trades/Knight/Buildings';target.mkdir(parents=True)
  source=root/'Apps/Game/Kingdoms_Unknown/Graphics/Sprites/Kingdoms_Unkown/Trades/Knight/Buildings'
  for file in source.glob('*atlas.*'):shutil.copyfile(file,target/file.name)
  examples=folder/'Graphics/Sprites/Examples';examples.mkdir();shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples/Transparent.png',examples/'Transparent.png')
  deps=root/'Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics/.deps/windows-x64'
  objects=[str(p) for p in (root/'Obj/Windows').glob('*.o') if p.name!='main.o'];exe=Path(temp)/'Check.exe'
  subprocess.run(['g++','-std=c++17','-pthread','-ISource','-I'+str(deps/'include/SDL2'),'Tests/Tile_Stamp_Render_Tests.cpp',*objects,'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],cwd=root,check=True)
  start,frame=scripts;frame.write_text('Call TE_Grid\nCall TE_Workspace\nGraphics Render\nCall TE_Input\nGraphics Update\nReturn\n')
  for plugin in ['Appeal_SDL2_Legacy_OpenGL_Graphics','Appeal_SDL2_Modern_OpenGL_Graphics']:
   start.write_text(f'Add_Dynamic_Module Graphics {plugin}\nAdd_Dynamic_Module Input Appeal_SDL2_Input\nAdd_Dynamic_Module Files Appeal_Standard_Files\nAdd_Dynamic_Module Storage Appeal_SQLite_Storage\nAdd_Dynamic_Module World Appeal_Standard_World\n'+f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'+f'Run {base}/Catalog\nRun {base}/Editor\n'+'''Graphics Add_Window Main "Tile stamp placement" 1600 1000
Graphics Set_GUI_Docking True
Graphics Set_GUI_Editor_Mode True
Graphics Set_GUI_Visible True
Set_Var TE_Default Transparent
Call TE_New
Set_Var TE_Render 1
Call TE_Rebuild
Set_Var TE_Dirty 0
Set_Var TE_Stamp_Mode 1
Set_Var TE_Visual_Size 48
Return
''')
   image=Path(temp)/'View.ppm';env=dict(os.environ,PATH=str(root)+os.pathsep+os.environ.get('PATH',''))
   result=subprocess.run([str(exe),base+'/'+start.stem,base+'/'+frame.stem,str(image),plugin+'.dll'],cwd=root,env=env,capture_output=True,text=True,timeout=60)
   assert result.returncode==0 and not result.stderr,(plugin,result.stdout,result.stderr)
   print(plugin+': '+result.stdout.strip())
  data=image.read_bytes().split(b'\n',3)[3]
  def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',binascii.crc32(kind+value)&0xffffffff)
  rows=b''.join(b'\0'+data[y*4800:(y+1)*4800] for y in range(1000))
  artifact=root/'Tests/Artifacts/Tile_Stamps.png';artifact.parent.mkdir(exist_ok=True)
  artifact.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1600,1000,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
finally:
 for script in scripts:script.unlink(missing_ok=True)
