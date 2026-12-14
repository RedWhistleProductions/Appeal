#!/usr/bin/env python3
"""Build Linux components in a disposable container; /source is read-only."""
import pathlib,subprocess,os,shutil,json
src=pathlib.Path('/source');root=pathlib.Path('/build');root.mkdir(exist_ok=True)
output=pathlib.Path('/output');logs=output/'Logs';logs.mkdir(exist_ok=True,parents=True)
def run(args,cwd=root,name=None):
 print('RUN '+(name or ' '.join(map(str,args))),flush=True)
 with (logs/((name or 'command')+'.log')).open('w') as log:
  result=subprocess.run(list(map(str,args)),cwd=cwd,stdout=log,stderr=subprocess.STDOUT)
 if result.returncode:
  print((logs/((name or 'command')+'.log')).read_text()[-9000:],flush=True);raise SystemExit(result.returncode)
for name in ['Source','Tests','Packaging','Modules','Plugins','Resources','Apps']:
 if name=='Apps':
  for app in ['Browser','Package_Manager','App_Browser','Storyboard','Game_Editor']:
   dest=root/'Apps/Utility'/app;dest.mkdir(parents=True,exist_ok=True)
   subprocess.run(['rsync','-a','--exclude=.git','--exclude=__pycache__',str(src/'Apps/Utility'/app)+'/',str(dest)+'/'],check=True)
 else:
  dest=root/name;dest.mkdir(exist_ok=True)
  subprocess.run(['rsync','-a','--exclude=.git','--exclude=.deps','--exclude=obj','--exclude=Obj','--exclude=__pycache__','--exclude=*.dll','--exclude=*.exe','--exclude=*.so','--exclude=*.o',str(src/name)+'/',str(dest)+'/'],check=True)
for name in ['Makefile','VERSION','LICENSE','README.md']:shutil.copy2(src/name,root/name)
for rel in ['Plugins/Physics/Appeal_Box2D_Physics/.deps/box2d/source','Plugins/Physics/Appeal_Jolt_Physics/.deps/jolt/source','Plugins/Network/Appeal_SDL2_Network/.deps/mbedtls/source','Plugins/Storage/Appeal_SQLite_Storage/.deps/sqlite','Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics/.deps/imgui','Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/.deps/imgui']:
 dest=root/rel;dest.mkdir(parents=True,exist_ok=True)
 subprocess.run(['rsync','-a','--exclude=.git','--exclude=build','--exclude=*.dll','--exclude=*.exe',str(src/rel)+'/',str(dest)+'/'],check=True)
box=root/'Plugins/Physics/Appeal_Box2D_Physics/.deps/box2d'
run(['cmake','-S',box/'source','-B',box/'build/linux','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_POSITION_INDEPENDENT_CODE=ON','-DBOX2D_SAMPLES=OFF','-DBOX2D_UNIT_TESTS=OFF','-DBOX2D_BENCHMARKS=OFF'],'/build','box-config')
run(['cmake','--build',box/'build/linux','-j4'],name='box-build')
(box/'lib/linux').mkdir(parents=True,exist_ok=True);shutil.copy2(next((box/'build/linux').rglob('libbox2d.a')),box/'lib/linux/libbox2d.a')
jolt=root/'Plugins/Physics/Appeal_Jolt_Physics/.deps/jolt'
opts=['-D'+key+'=OFF' for key in ['TARGET_UNIT_TESTS','TARGET_HELLO_WORLD','TARGET_PERFORMANCE_TEST','TARGET_SAMPLES','TARGET_VIEWER','INTERPROCEDURAL_OPTIMIZATION','GENERATE_DEBUG_SYMBOLS','USE_SSE4_1','USE_SSE4_2','USE_AVX','USE_AVX2','USE_AVX512','USE_LZCNT','USE_TZCNT','USE_F16C','USE_FMADD']]
run(['cmake','-S',jolt/'source/Build','-B',jolt/'build/linux','-DCMAKE_BUILD_TYPE=Distribution','-DCMAKE_POSITION_INDEPENDENT_CODE=ON',*opts],name='jolt-config')
run(['cmake','--build',jolt/'build/linux','-j4'],name='jolt-build')
mbed=root/'Plugins/Network/Appeal_SDL2_Network/.deps/mbedtls'
run(['cmake','-S',mbed/'source','-B',mbed/'build/linux','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_POSITION_INDEPENDENT_CODE=ON','-DENABLE_TESTING=OFF','-DENABLE_PROGRAMS=OFF'],name='mbed-config')
run(['cmake','--build',mbed/'build/linux','-j4'],name='mbed-build')
(mbed/'lib/linux').mkdir(parents=True,exist_ok=True)
for lib in ['libmbedtls.a','libmbedx509.a','libmbedcrypto.a']:shutil.copy2(next((mbed/'build/linux').rglob(lib)),mbed/'lib/linux'/lib)
run(['make','-f','Makefile','-j4'],name='engine')
for p in sorted((root/'Modules').glob('Appeal_Module_*')):
 run(['make','-f','Makefile','-j4'],p,p.name)
 if (p/'Test/Makefile').exists():run(['make','-f','Makefile','-j4'],p/'Test',p.name+'-Test')
for p in sorted((root/'Plugins').glob('*/*')):
 if not (p/'Makefile').exists() or p.name=='Appeal_Win32_Native_GUI':continue
 run(['make','-f','Makefile','-j4'],p,p.name)
run(['make','-f','Makefile','test'],name='core-tests')
run(['python3','Packaging/Build_Packages.py','--platform','linux','--output','/build/Release'],name='packages')
run(['python3','Packaging/Linux/Build_Deb.py','/build/Release'],name='deb')
run(['xvfb-run','-a','python3','Tests/Linux_Release_Tests.py','/build/Release'],name='release-tests')
destination=output/'Packages';destination.mkdir(exist_ok=True)
for file in (root/'Release').iterdir():
 if file.is_file():shutil.copy2(file,destination/file.name)
print('LINUX_RELEASE_PASSED',flush=True)
