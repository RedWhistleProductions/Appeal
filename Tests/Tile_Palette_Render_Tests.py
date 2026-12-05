"""Real palette pixels, sheet positions, hover and left/right SDL clicks on both backends."""
from pathlib import Path
import subprocess,tempfile,os,shutil,struct,zlib,binascii,uuid
root=Path(__file__).resolve().parent.parent;base=root/'Plugins/Graphics'
deps=base/'Appeal_SDL2_Legacy_OpenGL_Graphics/.deps/windows-x64'
with tempfile.TemporaryDirectory(prefix='Tile_Palette_Render_',dir=root/'Tests') as temp:
    folder=Path(temp);sprites=folder/'Graphics/Sprites/Examples';sprites.mkdir(parents=True)
    for file in ['Place_Holder_Tiles.png','Transparent.png']:
        shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples'/file,sprites/file)
    exe=folder/'Check.exe';image=folder/'View.ppm'
    objects=[str(p) for p in (root/'Obj/Windows').glob('*.o') if p.name!='main.o']
    subprocess.run(['g++','-std=c++17','-pthread','-ISource','-I'+str(deps/'include/SDL2'),'Tests/Tile_Palette_Render_Tests.cpp',*objects,'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],cwd=root,check=True)
    for plugin in ['Appeal_SDL2_Legacy_OpenGL_Graphics','Appeal_SDL2_Modern_OpenGL_Graphics']:
        env=dict(os.environ,PATH=str(root)+os.pathsep+os.environ.get('PATH',''))
        result=subprocess.run([str(exe),str(folder),str(base/plugin/(plugin+'.dll')),str(image)],cwd=root,env=env,capture_output=True,text=True,timeout=30)
        assert result.returncode==0 and not result.stderr,(plugin,result.stdout,result.stderr)
        print(plugin+': '+result.stdout.strip())
    artifact=root/'Tests/Artifacts/Tile_Palette.png';artifact.parent.mkdir(exist_ok=True)
    data=image.read_bytes().split(b'\n',3)[3]
    def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',binascii.crc32(kind+value)&0xffffffff)
    rows=b''.join(b'\0'+data[y*2700:(y+1)*2700] for y in range(700))
    artifact.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',900,700,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

with tempfile.TemporaryDirectory(prefix='Tile_Palette_Host_',dir=root/'Tests') as temp:
    folder=Path(temp);sprites=folder/'Graphics/Sprites/Examples';sprites.mkdir(parents=True)
    for file in ['Place_Holder_Tiles.png','Transparent.png']:
        shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples'/file,sprites/file)
    exe=folder/'Host.exe'
    subprocess.run(['g++','-std=c++17','-pthread','-ISource','-I'+str(deps/'include/SDL2'),'Tests/Tile_Palette_Render_Tests.cpp',*objects,'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],cwd=root,check=True)
    script_base='Utilities/Game_Editor/Level_Editor_2D/Tile_Editor'
    scripts=[root/'Resources/Appeal'/script_base/('Visual_'+uuid.uuid4().hex+'.Appeal') for _ in range(3)]
    start,frame,action=scripts
    try:
        frame.write_text('Call TE_Grid\nCall TE_Workspace\nGraphics Render\nCall TE_Input\nGraphics Update\nReturn\n')
        action.write_text('Call TE_Pick_Left\nReturn\n')
        for plugin in ['Appeal_SDL2_Legacy_OpenGL_Graphics','Appeal_SDL2_Modern_OpenGL_Graphics']:
            start.write_text(f'Add_Dynamic_Module Graphics {plugin}\nAdd_Dynamic_Module Input Appeal_SDL2_Input\nAdd_Dynamic_Module Files Appeal_Standard_Files\nAdd_Dynamic_Module Storage Appeal_SQLite_Storage\nAdd_Dynamic_Module World Appeal_Standard_World\n'+
                f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'+
                f'Run {script_base}/Catalog\nRun {script_base}/Editor\n'+'''Graphics Add_Window Main "Tile Map Editor 2D" 1440 900
Graphics Set_GUI_Docking True
Graphics Set_GUI_Editor_Mode True
Graphics Set_GUI_Visible True
Set_Var TE_Default red_100
Call TE_New
Set_Var TE_Render 1
Call TE_Rebuild
Set_Var TE_X 1
Set_Var TE_Y 1
Set_Var TE_Paint_Sprite blue_100
Call TE_Paint
Set_Var TE_Dirty 0
Set_Var TE_Visual_Size 40
Set_Var TE_Visual_Sheet_Layout 0
Return
''')
            image=folder/'Host.ppm'
            result=subprocess.run([str(exe),'--host',script_base+'/'+start.stem,script_base+'/'+frame.stem,script_base+'/'+action.stem,str(image),plugin+'.dll'],cwd=root,env=env,capture_output=True,text=True,timeout=30)
            assert result.returncode==0 and not result.stderr,(plugin,result.stdout,result.stderr)
            print(plugin+': '+result.stdout.strip())
        data=image.read_bytes().split(b'\n',3)[3]
        rows=b''.join(b'\0'+data[y*4320:(y+1)*4320] for y in range(900))
        artifact=root/'Tests/Artifacts/Tile_Palette_Editor.png'
        artifact.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1440,900,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
    finally:
        for file in scripts:file.unlink(missing_ok=True)
