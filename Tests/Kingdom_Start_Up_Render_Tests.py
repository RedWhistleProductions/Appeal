"""Timed splash/title startup and real keyboard/controller transitions."""
from pathlib import Path
import subprocess,tempfile,os,struct,zlib,binascii
ROOT=Path(__file__).resolve().parent.parent
APP=ROOT/'Apps/Games/Kingdoms_Unknown'
backends=['Appeal_SDL2_Legacy_OpenGL_Graphics','Appeal_SDL2_Modern_OpenGL_Graphics']
with tempfile.TemporaryDirectory(prefix='kingdom-startup-',dir=ROOT/'Obj') as folder:
    folder=Path(folder);exe=folder/'Check.exe';deps=ROOT/'Plugins/Graphics'/backends[0]/'.deps/windows-x64'
    objects=[str(p) for p in (ROOT/'Obj/Windows').glob('*.o') if p.name!='main.o']
    subprocess.run(['g++','-std=c++17','-pthread','-ISource','-I'+str(deps/'include/SDL2'),'Tests/Kingdom_Start_Up_Render_Tests.cpp',*objects,'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],cwd=ROOT,check=True)
    env=dict(os.environ,APPEAL_HOME=str(ROOT),APPEAL_DATA_FOLDER=str(folder/'User'),APPEAL_APPS_FOLDER=str(folder/'Library'),PATH=str(ROOT)+os.pathsep+os.environ.get('PATH',''))
    body=(APP/'Appeal/Main.Appeal').read_text();start=body.index('Loop While');end=body.index('Input Close_Controller')
    for backend,mode in [(backends[0],'Keyboard'),(backends[1],'Keyboard'),(backends[0],'Controller'),(backends[0],'Close')]:
        boot=folder/'Boot.Appeal';frame=folder/'Frame.Appeal'
        boot.write_text(body[:start].replace(backends[0],backend))
        frame.write_text(body[body.index('{',start)+1:body.rfind('}',start,end)]+'\nReturn\n')
        prefix=folder/(backend+'_'+mode)
        result=subprocess.run([str(exe),str(APP),str(boot),str(frame),str(prefix),backend+'.dll',mode],cwd=ROOT,env=env,capture_output=True,text=True,timeout=90)
        print(result.stdout,end='');assert result.returncode==0 and not result.stderr,(result.returncode,result.stdout,result.stderr)
        for ppm in folder.glob(backend+'_'+mode+'*.ppm'):
            header=ppm.read_bytes().split(b'\n',3);w,h=map(int,header[1].split());data=header[3]
            def chunk(kind,value):return struct.pack('>I',len(value))+kind+value+struct.pack('>I',binascii.crc32(kind+value)&0xffffffff)
            rows=b''.join(b'\0'+data[y*w*3:(y+1)*w*3] for y in range(h))
            out=ROOT/'Tests/Artifacts'/('Kingdom_Startup'+ppm.stem.replace(backend,'')+('_Modern' if 'Modern' in backend else '')+'.png');out.parent.mkdir(exist_ok=True)
            out.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))
