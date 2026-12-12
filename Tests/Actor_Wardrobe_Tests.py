"""Trade callbacks, sex/model routing, incomplete sets and profile persistence."""
from pathlib import Path
import copy
import json
import os
import shutil
import struct
import subprocess
import tempfile
import zlib

root=Path(__file__).resolve().parents[1]
app=root/'Apps/Utility/Game_Editor'

def png(path,color):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    path.parent.mkdir(parents=True,exist_ok=True)
    rows=(b'\0'+bytes(color)*4)*4
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',4,4,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))

with tempfile.TemporaryDirectory(prefix='Appeal_Wardrobe_') as folder:
    work=Path(folder);resources=work/'Resources';scripts=resources/'Appeal'
    scripts.mkdir(parents=True)
    shutil.copytree(app/'Appeal/Libraries/Actors',scripts/'Libraries/Actors')
    shutil.copytree(app/'Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1',resources/'Graphics/Meshes/Actors/Human_v0_3_WardrobeUV1')
    catalog=json.loads((app/'Graphics/Textures/Kingdoms_Unknown/Wardrobes/catalog.json').read_text())
    for trade in catalog['trades']:
        if trade['name'] in ['Farmer','Smith']:
            for sex,maps in trade['variants'].items():
                for binding in maps.values():
                    file=binding['texture'] if isinstance(binding,dict) else binding
                    color=(255,0,0)
                    if trade['name']=='Smith':color=(0,255,0)
                    png(resources/'Graphics/Textures'/file,color)
    path=resources/'Graphics/Textures/Kingdoms_Unknown/Wardrobes/catalog.json'
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(catalog))
    setup='''Add_Dynamic_Module Graphics Appeal_SDL2_Modern_OpenGL_Graphics
Add_Dynamic_Module Files Appeal_Standard_Files
Add_Dynamic_Module Storage Appeal_SQLite_Storage
Storage Open_Memory Wardrobe
Run Libraries/Actors/Trade_Wardrobe
Graphics Add_Window Main Wardrobe 640 480
Graphics Load_Actor Male Actors/Human_v0_3_WardrobeUV1/Male_v0_3_WardrobeUV1.glb
Graphics Load_Actor Female Actors/Human_v0_3_WardrobeUV1/Female_v0_3_WardrobeUV1.glb
Graphics Set_Actor_Morph Male Body_Build 0.6
Set_Var AW_Actor Male
Call AW_Activate
Print Var AW_Items
'''
    def run(body):
        (scripts/'Test.Appeal').write_text(setup+body+'\nGraphics Close_All\nStorage Close Wardrobe\nDone\n')
        result=subprocess.run([str(root/'Appeal.exe'),'Test'],cwd=root,env=dict(os.environ,APPEAL_RESOURCE_FOLDER=str(resources)),text=True,capture_output=True,timeout=30)
        assert result.returncode==0 and not result.stderr,(result.returncode,result.stdout,result.stderr)
        assert 'error' not in result.stdout.lower(),result.stdout
        return result.stdout.strip().splitlines()
    out=run(f'''
Set_Var AW_Next_Trade Farmer
Call AW_Select
Print Var AW_Trade
Graphics Save_Actor_Profile Male "{(work/'Male.profile').as_posix()}"
Set_Var AW_Actor Female
Set_Var Callback_Value 5
Call AW_Changed
Print Var AW_Trade
Graphics Save_Actor_Profile Female "{(work/'Female.profile').as_posix()}"
Set_Var AW_Actor Male
Set_Var AW_Next_Trade Apothecary
Call AW_Select
Print Var AW_Trade
Print Var AW_Status
Graphics Save_Actor_Profile Male "{(work/'Missing.profile').as_posix()}"
Set_Var AW_Next_Trade Smith
Call AW_Select
Print Var AW_Trade
Graphics Save_Actor_Profile Male "{(work/'Smith.profile').as_posix()}"
Graphics Save_Actor_Profile Female "{(work/'Female_After.profile').as_posix()}"
Set_Var AW_Next_Trade Original
Call AW_Select
Print Var AW_Trade
Graphics Save_Actor_Profile Male "{(work/'Original.profile').as_posix()}"
Graphics GUI_Begin_Frame
Graphics GUI_Begin_Window Wardrobe
Call AW_GUI
Graphics GUI_End_Window
Graphics Render
''')
    print('\n'.join(out))
    assert len(out[0].split('|'))==16
    assert out[1:]==['Farmer','Farmer','Farmer','Missing or unreadable wardrobe texture. Appearance unchanged.','Smith','Original'],out
    male=(work/'Male.profile').read_text();female=(work/'Female.profile').read_text()
    assert 'Farmer_Tunic.png' in male and 'Farmer_Tunic.png' in female
    assert 'Male_v0_3_WardrobeUV1.glb' in male and 'Female_v0_3_WardrobeUV1.glb' in female
    assert male==(work/'Missing.profile').read_text()
    assert female==(work/'Female_After.profile').read_text()
    assert 'Smith_Tunic.png' in (work/'Smith.profile').read_text()
    assert 'Wardrobe/' not in (work/'Original.profile').read_text()
    assert 'Morph "Body_Build" 0.600000024' in (work/'Original.profile').read_text()
    # A partially delivered set and a corrupt image must leave all slots intact.
    smith=next(x for x in catalog['trades'] if x['name']=='Smith')
    (resources/'Graphics/Textures'/smith['variants']['Male']['Belt']['texture']).write_bytes(b'not an image')
    out=run('Set_Var AW_Next_Trade Smith\nCall AW_Select\nPrint Var AW_Trade\nPrint Var AW_Status')
    assert out[-2:]==['Original','Missing or unreadable wardrobe texture. Appearance unchanged.'],out
    path.write_text('{invalid')
    out=run('Set_Var AW_Next_Trade Farmer\nCall AW_Select\nPrint Var AW_Trade')
    assert out[-1]=='Original' and out[0]=='Original',out
    print('ACTOR_WARDROBE_SCRIPT_TESTS_PASSED')
