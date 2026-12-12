"""Native storyboard model/session and real SDL/ImGui controls (no Tk)."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Apps/Utility/Storyboard'))
from model import Board  # Old serializer only: migration compatibility fixture.


def run(args, **kw):
    result = subprocess.run([str(x) for x in args], cwd=ROOT, text=True,
                            capture_output=True, timeout=120, **kw)
    if result.returncode or result.stderr:
        raise AssertionError((args, result.returncode, result.stdout, result.stderr))
    print(result.stdout.strip())
    return result.stdout


with tempfile.TemporaryDirectory(prefix='Storyboard_Native_', dir=ROOT/'Tests') as temp:
    folder = Path(temp)
    project = folder/'Project One'
    project.mkdir()
    legacy = Board(project)
    nodes = [legacy.create(title) for title in ('Legacy start', 'Legacy choice', 'Legacy shared')]
    legacy.link(nodes[0]['id'], nodes[2]['id'], 'decision', 'Yes', 'Ready == 1')
    legacy.link(nodes[1]['id'], nodes[2]['id'], 'event', 'Later')
    legacy.data['setup'] = nodes[0]['id']
    legacy.save()
    model_exe = folder/('Model.exe' if os.name=='nt' else 'Model')
    run(['g++', '-std=c++17', '-Wall', '-pthread', 'Tests/Storyboard_Native_Tests.cpp', '-o', model_exe])
    run([model_exe, project, ROOT/('Appeal.exe' if os.name=='nt' else 'Appeal')])
    reopened = Board(project)
    assert reopened.node(nodes[0]['id'])['script'] == nodes[0]['script']
    assert reopened.node(nodes[0]['id'])['title'].startswith('Native renamed')
    print('LEGACY_JSON_COMPATIBILITY_PASSED')
    if os.name == 'nt':
        import base64
        image = folder/'reference.png'
        image.write_bytes(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLttAAAAABJRU5ErkJggg=='))
        deps = ROOT/'Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics/.deps'
        objects = [str(p) for p in (ROOT/'Obj/Windows').glob('*.o') if p.name!='main.o']
        exe = folder/'Render.exe'
        run(['g++', '-std=c++17', '-pthread', '-ISource', '-I'+str(deps/'windows-x64/include/SDL2'), '-I'+str(deps/'imgui'),
             'Tests/Storyboard_Render_Tests.cpp', *objects, '-L'+str(deps/'windows-x64/lib'), '-lSDL2_image', '-lSDL2', '-o', exe])
        for backend in ('Legacy', 'Modern'):
            render_project = folder/backend
            render_project.mkdir()
            script = folder/('Start_'+backend+'.Appeal')
            frame = folder/('Frame_'+backend+'.Appeal')
            editor = ROOT/'Apps/Utility/Storyboard/Appeal/Utilities/Storyboard/Editor.Appeal'
            plugin = 'Appeal_SDL2_'+backend+'_OpenGL_Graphics'
            script.write_text(f'''Add_Dynamic_Module Graphics {plugin}
Set_Var Storyboard_Project "{render_project.as_posix()}"
Run "{editor.as_posix()}"
Graphics Add_Window Main "Storyboard native test" 1440 900
Graphics Set_GUI_Docking False
Graphics Set_GUI_Editor_Mode False
Graphics Set_GUI_Visible True
Graphics GUI_Begin_Fullscreen "Bananas Storyboard"
Call SB_Controls
Graphics Render
Graphics Update
Return
''')
            frame.write_text('Graphics GUI_Begin_Fullscreen "Bananas Storyboard"\nCall SB_Controls\nGraphics Render\nReturn\n')
            artifact = ROOT/'Tests/Artifacts'/('Storyboard_Native_'+backend+'.png')
            artifact.parent.mkdir(exist_ok=True)
            run([exe, script, frame, image, plugin+'.dll', artifact], env=dict(os.environ, PATH=str(ROOT)+os.pathsep+os.environ.get('PATH','')))
    else:
        print('SDL render harness currently Windows-only; model/session tests ran on this platform.')
print('STORYBOARD_NATIVE_TESTS_PASSED')
