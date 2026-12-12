"""Validate the v0.2 delivery without rewriting author-owned exports or reports.

Reuses the delivered CPU checks in isolation and runs its renderer against a
retained test FBO. Outputs engineering previews under Tests/Artifacts/Human_v0_2.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib

root = Path(__file__).resolve().parents[1]
asset = root / 'Apps/Utility/Game_Editor/Assets/Actors/Human_v0_2'
app = root / 'Apps/Utility/Game_Editor'
plugin = root / 'Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics'
env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ.get('PATH', ''))
roundtrip = '--blender-roundtrip' in sys.argv[1:]


def png(path, w, h, rgb):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    rows = b''.join(b'\0' + rgb[y*w*3:(y+1)*w*3] for y in range(h))
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


with tempfile.TemporaryDirectory(prefix='Appeal_Human_Engineering_') as folder:
    temp = Path(folder)
    isolated = temp / 'AuthorValidation'
    isolated.mkdir()
    for name in ['Generate_Humans.py', 'Validate_Humans.py', 'manifest.json']:
        shutil.copy2(asset / name, isolated / name)
    shutil.copytree(asset / 'Exports', isolated / 'Exports')
    subprocess.run(['python', str(isolated / 'Validate_Humans.py')], check=True, env=env)
    manifest = json.loads((asset / 'manifest.json').read_text())
    resources = temp / 'Resources'
    meshes = resources / 'Graphics/Meshes'
    meshes.mkdir(parents=True)
    hashes = {}
    for item in manifest['assets']:
        path = asset / item['file']
        raw = path.read_bytes()
        size = struct.unpack_from('<I', raw, 12)[0]
        doc = json.loads(raw[20:20+size])
        assert [x['name'] for x in doc['materials']] == [x['name'] for x in manifest['materials']]
        assert doc['meshes'][0]['extras']['targetNames'] == manifest['morphs']
        assert {x['name'] for x in doc['animations']} == set(manifest['clips'])
        installed = app / 'Graphics/Meshes/Actors/Human_v0_2' / path.name
        assert installed.read_bytes() == raw, f'App asset differs: {installed}'
        hashes[path.name] = hashlib.sha256(raw).hexdigest()
        shutil.copy2(path, meshes / path.name)

    if roundtrip:
        launcher = Path(os.environ['LOCALAPPDATA']) / 'Microsoft/WindowsApps/blender-launcher.exe'
        assert launcher.exists(), 'Microsoft Store Blender launcher unavailable'
        job = temp / 'Roundtrip.py'
        exported = temp / 'Blender_Exports'
        exported.mkdir()
        job.write_text('''import bpy, sys, json
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
native, out = map(Path,args)
for variant in ['Male_v0_2','Female_v0_2']:
    bpy.ops.wm.open_mainfile(filepath=str(native/(variant+'.blend')))
    result=bpy.ops.export_scene.gltf(filepath=str(out/(variant+'.glb')),export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True)
    assert 'FINISHED' in result
(out/'Blender_Roundtrip.json').write_text(json.dumps({'blender':bpy.app.version_string,'export':'GLB, ACTIONS, skins and morphs; defaults otherwise'},indent=2))
''')
        subprocess.run([str(launcher), '--background', '--python-exit-code', '1', '--python', str(job), '--', str(asset/'Native'), str(exported)], check=True, env=env, timeout=120)
        # App aliases can return before the launched application finishes.
        deadline = time.monotonic() + 90
        while not (exported/'Blender_Roundtrip.json').exists():
            assert time.monotonic() < deadline, 'Blender did not complete the export job'
            time.sleep(.2)
        for item in manifest['assets']:
            path = exported / Path(item['file']).name
            assert path.exists()
            raw = path.read_bytes()
            size = struct.unpack_from('<I',raw,12)[0]
            doc = json.loads(raw[20:20+size])
            assert {x['name'] for x in doc['animations']} == set(manifest['clips']), [x['name'] for x in doc['animations']]
            assert [x['name'] for x in doc['materials']] == [x['name'] for x in manifest['materials']], 'Blender changed material slot order'
            assert hashlib.sha256(raw).hexdigest() != hashes[path.name], 'Expected a new Blender export, not the original bytes'
            shutil.copy2(path, meshes/path.name)

    cpp = root / 'Tests/Human_Actor_Render_Tests.cpp'
    exe = temp / ('human.exe' if os.name == 'nt' else 'human')
    command = ['g++', '-std=c++17', '-I'+str(plugin/'src'), str(cpp), str(plugin/'src/Actor.cpp')]
    if os.name == 'nt':
        deps = plugin / '.deps/windows-x64'
        command += ['-I'+str(deps/'include'), '-L'+str(deps/'lib'), '-lSDL2', '-lopengl32']
    subprocess.run(command + ['-o', str(exe)], check=True)
    args = [str(exe), str(resources)]
    if os.name == 'nt':
        args += [str(plugin/(plugin.name+'.dll')), str(temp/'Previews')]
    subprocess.run(args, check=True, env=env, cwd=root, timeout=60)
    if os.name == 'nt':
        output = root / 'Tests/Artifacts/Human_v0_2'
        if roundtrip:
            output = output / 'Blender_Roundtrip'
        output.mkdir(parents=True, exist_ok=True)
        images = {}
        for path in (temp/'Previews').glob('*.ppm'):
            magic, dimensions, depth, rgb = path.read_bytes().split(b'\n', 3)
            w, h = map(int, dimensions.split())
            assert magic == b'P6' and depth == b'255' and len(rgb) == w*h*3
            # Both actors must be visible; reject black/empty captures.
            for left, right in [(0, w//2), (w//2, w)]:
                visible = sum(rgb[(y*w+x)*3:(y*w+x)*3+3] not in (b'\x18\x1c\x22', b'\0\0\0') for y in range(h) for x in range(left, right))
                assert visible > 5000, (path.name, visible)
            images[path.stem] = rgb
            png(output/(path.stem+'.png'), w, h, rgb)
        assert len(images) == 14
        assert len({images[x] for x in ['Front','Side','ThreeQuarter','Wave']}) == 4
        for clip in manifest['clips']:
            for left, right in [(0,w//2),(w//2,w)]:
                assert any(images[clip+'_Start'][(y*w+left)*3:(y*w+right)*3] != images[clip+'_Quarter'][(y*w+left)*3:(y*w+right)*3] for y in range(h)), f'No rendered motion: {clip}, half {left}'
        for morph in manifest['morphs']:
            for left, right in [(0,w//2),(w//2,w)]:
                assert any(images[morph][(y*w+left)*3:(y*w+right)*3] != images['Wave'][(y*w+left)*3:(y*w+right)*3] for y in range(h)), f'No rendered morph: {morph}, half {left}'
        (output/'Validation.json').write_text(json.dumps({'assets': hashes, 'rendered_assets': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in meshes.glob('*.glb')}, 'checks': 'isolated structural/rebuild, manifest names, app byte identity, importer/shared rig/bind pose, clips, morphs, retained-FBO rendered views and nonempty distinct pixels passed', 'recording': 'not exercised', 'blender_reexport': json.loads((exported/'Blender_Roundtrip.json').read_text()) if roundtrip else 'not exercised'}, indent=2))
    print('HUMAN_V0_2_ENGINEERING_INTEGRATION_PASSED')
