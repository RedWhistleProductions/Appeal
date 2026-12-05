"""Actual Appeal scripts: visual selection, active-layer picking, filters and shared host."""
from pathlib import Path
import subprocess,tempfile,shutil,uuid
root=Path(__file__).resolve().parent.parent
base='Utilities/Game_Editor/Level_Editor_2D/Tile_Editor'
script=root/'Apps/Utility/Game_Editor/Appeal'/base/('Palette_Test_'+uuid.uuid4().hex+'.Appeal')
def run(folder,body,plugin='Appeal_SDL2_Legacy_OpenGL_Graphics'):
    script.write_text(f'Add_Dynamic_Module Graphics {plugin}\nAdd_Dynamic_Module Input Appeal_SDL2_Input\nAdd_Dynamic_Module Files Appeal_Standard_Files\nAdd_Dynamic_Module Storage Appeal_SQLite_Storage\nAdd_Dynamic_Module World Appeal_Standard_World\n'+
        f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'+
        f'Run {base}/Catalog\nRun {base}/Editor\n'+body+'\nGraphics Close_All\nStorage Close Tile_Editor\nDone\n',encoding='utf-8')
    result=subprocess.run([str(root/'Appeal.exe'),base+'/'+script.stem],cwd=root,capture_output=True,text=True,timeout=30)
    assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
    return result.stdout.strip().splitlines()
try:
 with tempfile.TemporaryDirectory(prefix='Tile_Palette_',dir=root/'Tests') as temp:
    folder=Path(temp);images=folder/'Graphics/Sprites/Examples';images.mkdir(parents=True)
    for file in ['Place_Holder_Tiles.png','Transparent.png']:
        shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples'/file,images/file)
    out=run(folder,'''Set_Var TE_Default red_100
Call TE_New
Set_Var TE_Dirty 0
Set_Var TE_X 0
Set_Var TE_Y 0
Call TE_Pick_Right
Call TE_Pick_From_Map
Print Var TE_Default
Print Var TE_Dirty
Print Var TE_Pick_Mode
Print (World Get_Tile Map 0 0 Name)
Call TE_Add_Layer
Set_Var TE_Dirty 0
Call TE_Pick_Left
Call TE_Pick_From_Map
Print Var TE_Pick_Mode
Set_Var TE_Paint_Sprite Transparent
Call TE_Paint
Set_Var TE_Dirty 0
Call TE_Pick_From_Map
Print Var TE_Brush
Print Var TE_Dirty
Set_Var TE_Layer 0
Call TE_Select_Layer
Storage Execute_SQL "UPDATE Editor_Layer_Folders SET Enabled='0' WHERE Section='Map';"
Call TE_Update_Palette
Print Var TE_Palette_Count
Call TE_Pick_Left
Call TE_Pick_From_Map
Print Var TE_Brush
Print Var TE_Dirty
Storage Execute_SQL "INSERT INTO Editor_Visual_Draw VALUES('777','blue_100','Examples/Place_Holder_Tiles.png',64,64,88,1);"
Set_Var TE_Visual_Hit 777
Set_Var TE_Visual_Button 2
Call TE_Visual_Select
Print Var TE_Default
Print Var TE_Dirty
Set_Var TE_Visual_Hit -1
Call TE_Visual_Select
Print Var TE_Default
''')
    assert out==['red_100','0','0','red_100','1','Transparent','0','0','red_100','0','blue_100','0','blue_100'],out
    # Render both standalone and embedded palettes, testing the exact native bridge.
    for plugin in ['Appeal_SDL2_Legacy_OpenGL_Graphics','Appeal_SDL2_Modern_OpenGL_Graphics']:
        out=run(folder,'''Set_Var TE_Default red_100
Call TE_New
Graphics Add_Window Main "Palette integration" 1400 900
Graphics Set_GUI_Docking True
Graphics Set_GUI_Editor_Mode True
Graphics Set_GUI_Visible True
Set_Var TE_Render 1
Set_Var TE_Dirty 0
Call TE_Workspace
Graphics Render
Call TE_Input
Graphics Update
Call TE_Workspace
Graphics Render
Graphics Update
If (Graphics GUI_Viewport_Value TE_Visual_Tiles Width) > 0 { Print PALETTE_VISIBLE }
Print (Storage Get_Field Editor_Visual_Draw Name red_100 File)
Set_Var TE_Brush red_100
Call TE_Show_Brush_Sheet
Print Var TE_Visual_Sheet
Run Utilities/Game_Editor/Level_Editor_2D/Editor
Set_Var GE_Mode Tile
Call LE_Workspace
Graphics Render
Call TE_Input
Graphics Update
If (Graphics GUI_Viewport_Value TE_Visual_Tiles Width) > 0 { Print EMBEDDED_VISIBLE }
Call LE_New
Set_Var GE_Mode Level
Call LE_Workspace
Graphics Render
Graphics Update
Print Var TE_Visual_Drawn
If (Graphics GUI_Viewport_Value TE_Visual_Tiles Width) == 0 { Print HIDDEN_IN_LEVEL }
''',plugin)
        assert out==['PALETTE_VISIBLE','Examples/Place_Holder_Tiles.png','Examples/Place_Holder_Tiles.png','EMBEDDED_VISIBLE','0','HIDDEN_IN_LEVEL'],out
    print('TILE_PALETTE_TESTS_PASSED')
finally:script.unlink(missing_ok=True)
