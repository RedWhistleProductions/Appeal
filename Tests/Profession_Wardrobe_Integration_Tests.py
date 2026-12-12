"""Delivered WardrobeUV1 maps, all trade-selector callbacks, render checks and UI."""
from pathlib import Path
import hashlib
import json
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

root=Path(__file__).resolve().parents[1]
app=root/'Apps/Utility/Game_Editor'
source=root/'Apps/Utility/Game_Editor/Assets/Wardrobes/Professions_v1'
graphics=root/'Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics'
manifest=json.loads((source/'manifest.json').read_text())
catalog=json.loads((app/'Graphics/Textures/Kingdoms_Unknown/Wardrobes/catalog.json').read_text())
assert [p['name'] for p in manifest['professions']]==[p['name'] for p in catalog['trades']]
assert [p['trade_id'] for p in manifest['professions']]==[p['id'] for p in catalog['trades']]
assert all('WardrobeUV1' in m['file'] for m in catalog['models'])
for path in (source/'Models').glob('*.glb'):
    assert path.read_bytes()==(app/'Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1'/path.name).read_bytes()
for path in (source/'Textures').glob('*.png'):
    assert path.read_bytes()==(app/'Graphics/Textures/Wardrobes/Professions_v1'/path.name).read_bytes()
for recipe,trade in zip(manifest['professions'],catalog['trades']):
    for sex in ['Male','Female']:
        for override in recipe['material_overrides'].values():
            item=trade['variants'][sex][override['material']]
            assert item['texture']==manifest['texture_runtime_root']+Path(override['texture']).name
            assert item['multiply']==override['multiply']

def png(path,w,h,rgb):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    rows=b''.join(b'\0'+rgb[y*w*3:(y+1)*w*3] for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

with tempfile.TemporaryDirectory(prefix='Appeal_Profession_Selector_') as folder:
    work=Path(folder);res=work/'Resources';scripts=res/'Appeal'
    scripts.mkdir(parents=True)
    shutil.copytree(app/'Appeal/Libraries/Actors',scripts/'Libraries/Actors')
    shutil.copytree(app/'Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1',res/'Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1')
    shutil.copytree(app/'Graphics/Textures/Wardrobes',res/'Graphics/Textures/Wardrobes')
    shutil.copytree(app/'Graphics/Textures/Kingdoms_Unknown/Wardrobes',res/'Graphics/Textures/Kingdoms_Unknown/Wardrobes')
    env=dict(os.environ,APPEAL_RESOURCE_FOLDER=str(res),PATH=str(root)+os.pathsep+os.environ.get('PATH',''))
    entry=app/'Appeal/Utilities/Game_Editor/Actor_Editor/Wardrobes/Main.Appeal'
    if '--ui' in sys.argv:
        body=entry.read_text().replace('Kingdoms Unknown - Profession Wardrobes','Wardrobe selector verification')
        (scripts/'Preview.Appeal').write_text(body)
        subprocess.run([str(root/'Appeal.exe'),'Preview'],cwd=root,env=env,check=True)
        raise SystemExit(0)
    body=entry.read_text().replace('Loop While Var AE_Open == 1','Set_Var AE_Check_Frame 0\nLoop While Var AE_Check_Frame < 4').replace('    Graphics Update','    Set_Var AE_Check_Frame (Add Var AE_Check_Frame 1)\n    Graphics Update')
    checks=[]
    for sex in ['Male','Female']:
        checks+=['Set_Var AW_Actor '+sex,f'Graphics Set_Actor_Morph {sex} Body_Build 0.6',f'Graphics Actor_Material {sex} 0 "" 0.5 0.4 0.3']
        for recipe in manifest['professions']:
            path=work/(sex+'_'+recipe['name']+'.profile')
            checks+=['Set_Var Callback_Value '+str(recipe['trade_id']),'Call AW_Changed','Print Var AW_Trade',f'Graphics Save_Actor_Profile {sex} "{path.as_posix()}"']
    body=body.replace('Graphics Close_All','\n'.join(checks)+'\nGraphics Close_All')
    (scripts/'Smoke.Appeal').write_text(body)
    result=subprocess.run([str(root/'Appeal.exe'),'Smoke'],cwd=root,env=env,capture_output=True,text=True,timeout=60)
    assert result.returncode==0 and not result.stderr and 'error' not in result.stdout.lower(),(result.returncode,result.stdout,result.stderr)
    assert result.stdout.strip().splitlines()==[p['name'] for sex in ['Male','Female'] for p in manifest['professions']],result.stdout
    for sex in ['Male','Female']:
        for recipe in manifest['professions']:
            lines=(work/(sex+'_'+recipe['name']+'.profile')).read_text().splitlines()
            assert 'WardrobeUV1' in lines[0]
            material={int(parts[1]):parts for parts in map(shlex.split,lines) if parts[0]=='Material'}
            assert 'Morph "Body_Build" 0.600000024' in lines
            assert all(abs(float(a)-b)<1e-6 for a,b in zip(material[0][3:],[.5,.4,.3]))
            for slot,override in recipe['material_overrides'].items():
                row=material[int(slot)]
                assert row[2]=='Wardrobe/'+manifest['texture_runtime_root']+Path(override['texture']).name
                assert all(abs(float(a)-b)<1e-6 for a,b in zip(row[3:],override['multiply']))
    print('ALL_30_PROFESSION_SELECTOR_CALLBACKS_PASSED')
    # Reuse the asset author's read-only native helper against installed runtime
    # bytes. Reports/previews are written only to this engineering test folder.
    meshes=res/'Graphics/Meshes'
    for path in (source/'Models').glob('*.glb'):shutil.copy2(path,meshes/path.name)
    # The standalone asset helper uses flat Wardrobes/ aliases; installed app
    # recipes and the selector use Wardrobes/Professions_v1/.
    for path in (source/'Textures').glob('*.png'):shutil.copy2(path,res/'Graphics/Textures/Wardrobes'/path.name)
    fonts=res/'Graphics/Fonts';fonts.mkdir()
    shutil.copy2(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/segoeui.ttf',fonts/'Wardrobe.ttf')
    exe=work/'Wardrobes.exe';deps=graphics/'.deps/windows-x64'
    subprocess.run(['g++','-std=c++17','-I'+str(graphics/'src'),'-I'+str(deps/'include'),str(source/'Validate_And_Preview.cpp'),str(graphics/'src/Actor.cpp'),'-L'+str(deps/'lib'),'-lSDL2','-lopengl32','-o',str(exe)],check=True)
    subprocess.run([str(exe),str(res),str(graphics/(graphics.name+'.dll')),str(work/'Previews'),'all'],check=True,env=env,cwd=root,timeout=60)
    out=root/'Tests/Artifacts/Profession_Wardrobes';out.mkdir(parents=True,exist_ok=True)
    for name in ['All_Professions','Smith']:
        path=work/'Previews'/(name+'.ppm')
        if path.exists():
            magic,dimensions,depth,rgb=path.read_bytes().split(b'\n',3);w,h=map(int,dimensions.split())
            assert magic==b'P6' and depth==b'255'
            png(out/(name+'.png'),w,h,rgb)
    shutil.copy2(work/'Previews/Render_Validation.json',out/'Render_Validation.json')
    (out/'Integration_Validation.json').write_text(json.dumps({'models':'WardrobeUV1, installed bytes match source','selector':'all 15 trade callbacks on both actors; manifest IDs, texture paths and RGB multipliers verified','customization':'skin color and body morph retained','textures':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source/'Textures').glob('*.png')}},indent=2))
    print('PROFESSION_WARDROBE_INTEGRATION_PASSED')
