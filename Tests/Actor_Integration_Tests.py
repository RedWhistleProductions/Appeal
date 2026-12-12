from pathlib import Path
import os,subprocess,shutil,tempfile
root=Path(__file__).resolve().parents[1]
# Every standalone actor loop owns a fresh command frame. An accumulating queue
# repeats controls with identical ImGui IDs even though the host exits cleanly.
for entry in [
 root/'Modules/Appeal_Module_Graphics/Graphics_Examples/Appeal/Examples/Graphics/Actor_Editor.Appeal',
 root/'Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Main.Appeal',
 root/'Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Human_v0_3/Main.Appeal',
 root/'Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Wardrobes/Main.Appeal',
]:
 body=entry.read_text().split('Loop While Var AE_Open == 1',1)[1]
 assert body.index('Graphics GUI_Begin_Frame') < body.index('Graphics GUI_Begin_Window'), entry
_temp=tempfile.TemporaryDirectory(prefix='Appeal_Actor_Host_')
work=Path(_temp.name)
resources=work/'ActorResources';scripts=resources/'Appeal';scripts.mkdir(parents=True,exist_ok=True)
app=root/'Apps/Utility/Game_Editor'
shutil.copytree(app/'Appeal/Libraries/Actors',scripts/'Libraries/Actors')
shutil.copytree(app/'Graphics/Textures/Kingdoms_Unknown/Wardrobes',resources/'Graphics/Textures/Kingdoms_Unknown/Wardrobes')
meshes=resources/'Graphics/Meshes';meshes.mkdir(parents=True)
for path in (root/'Plugins/Graphics/Appeal_SDL2_Modern_OpenGL_Graphics/Tests/Fixtures').glob('*.glb'):shutil.copy2(path,meshes/path.name)
script='''Add_Dynamic_Module Graphics Appeal_SDL2_Modern_OpenGL_Graphics
Add_Dynamic_Module Video Appeal_FFmpeg_Video
Graphics Add_Window Main "Animation integration test" 256 256
Graphics Load_Actor Actor Fixture.glb
Graphics Play_Actor_Clip Actor Move 0
Graphics Actor_Playback Actor 1 1 1
Print (Graphics Actor_Info Actor Clip)
Graphics Set_Actor_Morph Actor Wide 0.5
Graphics GUI_Begin_Window Customization
Graphics GUI_Actor_Editor Actor
Graphics GUI_End_Window
Graphics Set_GUI_Visible True
Print (Video Record_Start "OUTPUT" 256 256 24)
Set_Var Frame 0
Loop While Var Frame < 12
{
    Graphics Seek_Actor Actor (Divide Var Frame 24)
    Graphics Render
    Print (Video Record_Frame)
    Set_Var Frame (Add Var Frame 1)
}
Print (Video Record_Time)
Print (Video Record_Stop)
Graphics Close_All
Print "ACTOR_APPEAL_RECORDING_PASSED"
Done
'''.replace('OUTPUT',(work/'Actor_Capture.mkv').as_posix())
(scripts/'Actor_Integration.Appeal').write_text(script)
env=dict(os.environ,APPEAL_RESOURCE_FOLDER=str(resources),PATH=str(root)+os.pathsep+os.environ.get('PATH',''))
p=subprocess.run([str(root/'Appeal.exe'),'Actor_Integration'],cwd=root,env=env,text=True,capture_output=True,timeout=30);print(p.stdout);print(p.stderr);assert p.returncode==0 and not p.stderr and 'ACTOR_APPEAL_RECORDING_PASSED' in p.stdout and 'Move\n' in p.stdout and '\n0.500000\n' in p.stdout and p.stdout.splitlines().count('1')==14,(p.returncode,p.stdout,p.stderr)
# Open the complete editor for four frames through the actual script host.
shutil.copytree(root/'Modules/Appeal_Module_Graphics/Graphics_Examples/Graphics/Meshes/Actors',resources/'Graphics/Meshes/Actors',dirs_exist_ok=True)
body=(root/'Modules/Appeal_Module_Graphics/Graphics_Examples/Appeal/Examples/Graphics/Actor_Editor.Appeal').read_text().replace('Loop While Var AE_Open == 1','Set_Var AE_Check_Frame 0\nLoop While Var AE_Check_Frame < 4').replace('    Graphics Update','    Set_Var AE_Check_Frame (Add Var AE_Check_Frame 1)\n    Graphics Update')
(scripts/'Actor_Editor_Smoke.Appeal').write_text(body)
p=subprocess.run([str(root/'Appeal.exe'),'Actor_Editor_Smoke'],cwd=root,env=env,text=True,capture_output=True,timeout=30);print(p.stdout);print(p.stderr);assert p.returncode==0 and not p.stderr and 'Error' not in p.stdout,(p.returncode,p.stdout,p.stderr)
print('ACTOR_EDITOR_SCRIPT_SMOKE_PASSED')

# Exercise the app-owned editor as well as the module example after layout moves.
shutil.copytree(root/'Apps/Utility/Game_Editor/Graphics/Meshes/Actors/Human_v0_2',resources/'Graphics/Meshes/Actors/Human_v0_2')
body=(root/'Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Actor_Editor/Main.Appeal').read_text().replace('Loop While Var AE_Open == 1','Set_Var AE_Check_Frame 0\nLoop While Var AE_Check_Frame < 4').replace('    Graphics Update','    Set_Var AE_Check_Frame (Add Var AE_Check_Frame 1)\n    Graphics Update')
(scripts/'Bananas_Actor_Editor_Smoke.Appeal').write_text(body)
p=subprocess.run([str(root/'Appeal.exe'),'Bananas_Actor_Editor_Smoke'],cwd=root,env=env,text=True,capture_output=True,timeout=30)
assert p.returncode==0 and not p.stderr and 'Error' not in p.stdout,(p.returncode,p.stdout,p.stderr)
print('BANANAS_ACTOR_EDITOR_SCRIPT_SMOKE_PASSED')

# Exercise the app projection with a portrait drawable, not only its default.
portrait=body.replace('1280 800','800 1280').replace('Graphics Close_All','Print Var AE_Width\nPrint Var AE_Height\nPrint Var AE_Half_X\nPrint Var AE_Half_Y\nGraphics Close_All')
(scripts/'Bananas_Actor_Editor_Portrait.Appeal').write_text(portrait)
p=subprocess.run([str(root/'Appeal.exe'),'Bananas_Actor_Editor_Portrait'],cwd=root,env=env,text=True,capture_output=True,timeout=30)
assert p.returncode==0 and not p.stderr and 'Error' not in p.stdout,(p.returncode,p.stdout,p.stderr)
width,height,half_x,half_y=map(float,p.stdout.splitlines()[-4:])
assert width>0 and height>0 and half_x>=2 and half_y>=1.25
assert abs(half_x/half_y-width/height)<1e-5,(width,height,half_x,half_y)
print('BANANAS_ACTOR_EDITOR_PORTRAIT_ASPECT_PASSED')

_temp.cleanup()
