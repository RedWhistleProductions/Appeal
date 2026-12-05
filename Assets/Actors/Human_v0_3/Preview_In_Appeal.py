"""Rebuild an asset-only validator and capture previews with the existing runtime.
Run from anywhere: python Assets/Actors/Human_v0_3/Preview_In_Appeal.py
Windows rendering requires the already-built Graphics and FFmpeg plugin DLLs.
"""
from pathlib import Path
import os,subprocess,tempfile,shutil,struct,zlib,json,hashlib,argparse
asset=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--exports',type=Path,default=asset/'Exports')
parser.add_argument('--output',type=Path,default=asset/'Previews')
args=parser.parse_args()
project=asset.parents[2]
graphics=project/'Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics'
video=project/'Plugins/Video/Appeal_FFmpeg_Video'
def save_png(path,w,h,pixels):
 def chunk(tag,buf):return struct.pack('>I',len(buf))+tag+buf+struct.pack('>I',zlib.crc32(tag+buf)&0xffffffff)
 data=b''.join(b'\0'+pixels[y*w*3:(y+1)*w*3] for y in range(h))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))
with tempfile.TemporaryDirectory(prefix='Appeal_Human_Preview_') as folder:
 temp=Path(folder);resources=temp/'Resources';meshes=resources/'Graphics/Meshes';meshes.mkdir(parents=True)
 for p in args.exports.glob('*.glb'):shutil.copy2(p,meshes/p.name)
 exe=temp/('validate.exe' if os.name=='nt' else 'validate')
 command=['g++','-std=c++17','-I'+str(graphics/'src'),'-I'+str(project/'Modules/Appeal_Module_Video/src'),str(asset/'Validate_And_Preview.cpp'),str(graphics/'src/Actor.cpp')]
 if os.name=='nt':command+=['-I'+str(graphics/'.deps/windows-x64/include'),'-L'+str(graphics/'.deps/windows-x64/lib'),'-lSDL2','-lopengl32']
 subprocess.run(command+['-o',str(exe)],check=True)
 env=dict(os.environ,PATH=str(project)+os.pathsep+os.environ.get('PATH',''))
 native_args=[str(exe),str(resources)]
 if os.name=='nt':native_args += [str(graphics/(graphics.name+'.dll')),str(temp/'Previews'),str(video/(video.name+'.dll'))]
 result=subprocess.run(native_args,check=True,env=env,cwd=project,timeout=60,text=True,capture_output=True)
 print(result.stdout,end='')
 if result.stderr:print(result.stderr,end='')
 if os.name=='nt':
  out=args.output;out.mkdir(exist_ok=True)
  for name in ['Front','ThreeQuarter','Side','Wave','Walk_InPlace','Hands_Open','Hands_Closed','Hand_Detail_Open','Hand_Detail_Closed']:
   magic,dimensions,depth,data=(temp/'Previews'/(name+'.ppm')).read_bytes().split(b'\n',3);w,h=map(int,dimensions.split());assert magic==b'P6' and depth==b'255';save_png(out/(name+'.png'),w,h,data)
  shutil.copy2(temp/'Previews/Hand_Open_Close_Preview.mkv',out/'Hand_Open_Close_Preview.mkv')
  assert 'RENDERED_PREVIEW_DECODED_PIXEL_ROUNDTRIP_PASSED' in result.stdout
  report={'method':'retained framebuffer; no window-front-buffer capture','tests':result.stdout.splitlines(),'decoded_video':'first and 1-second frames match submitted RGBA byte-for-byte; motion verified','assets':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in args.exports.glob('*.glb')},'graphics_dll_sha256':hashlib.sha256((graphics/(graphics.name+'.dll')).read_bytes()).hexdigest()}
  (out/'Runtime_Validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 else:print('CPU validation only; this runner has no Linux preview integration yet.')
