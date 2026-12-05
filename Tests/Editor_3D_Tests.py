# Real script/database tests for independent 3D maps and game-scoped layouts.
from pathlib import Path
import subprocess,tempfile,uuid
root=Path(__file__).resolve().parent.parent
base='Utilities/Game_Editor/Level_Editor_3D'
script=root/'Apps/Utility/Game_Editor/Appeal'/base/('Test_'+uuid.uuid4().hex+'.Appeal')
def run(folder,body,gui=False):
    pre='Add_Dynamic_Module Graphics Appeal_SDL2_Legacy_OpenGL_Graphics\nAdd_Dynamic_Module Input Appeal_SDL2_Input\nAdd_Dynamic_Module Files Appeal_Standard_Files\nAdd_Dynamic_Module Storage Appeal_SQLite_Storage\nAdd_Dynamic_Module World Appeal_Standard_World\n'
    pre+=f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'
    pre+='Run Utilities/Game_Editor/Level_Editor_2D/Tile_Editor/Catalog\nRun Utilities/Game_Editor/Level_Editor_2D/Tile_Editor/Editor\nRun Utilities/Game_Editor/Level_Editor_2D/Editor\nRun Utilities/Game_Editor/Editor\n'
    script.write_text(pre+f'Run {base}/Editor\n'+body+'\nGraphics Close_All\nStorage Close Tile_Editor\nDone\n',encoding='utf-8')
    p=subprocess.run([str(root/'Appeal.exe'),base+'/'+script.stem],cwd=root,capture_output=True,text=True,timeout=30)
    assert p.returncode==0 and not p.stderr,(p.stdout,p.stderr)
    return p.stdout.strip().splitlines()
try:
 with tempfile.TemporaryDirectory(prefix='Editor_3D_',dir=root/'Tests') as temp:
    folder=Path(temp)
    out=run(folder,'''Set_Var T3_Name Blocks
Set_Var T3_Slice 2
Set_Var T3_X 1
Set_Var T3_Z 3
Set_Var T3_Paint_Tile Brick
Call T3_Paint
Call T3_Save
Print (Storage Get_Field T3_Cells Key 1:2:3 Tile)
Set_Var T3_Paint_Tile ""
Call T3_Paint
Print (Storage Get_Field T3_Cells Key 1:2:3 Tile)
Call T3_Load
Print (Storage Get_Field T3_Cells Key 1:2:3 Tile)
Set_Var GE_Mode Level3D
Set_Var E3_Game First
Storage Set_Field E3_Context Name Game Value First
Set_Var E3_Name Level
Set_Var E3_Assign Blocks
Call E3_Assign_Map
Set_Var E3_X 1
Call E3_Assign_Map
Set_Var E3_New_Height 2
Set_Var E3_Height 2
Set_Var E3_Y 1
Call E3_Assign_Map
Call E3_Save
Print Var E3_Dirty
Print Var E3_Level_Count
Storage Execute_SQL "CREATE TEMP VIEW E3_Link_Test AS SELECT 'All' AS Name,count(*) AS Count FROM Editor3D_LevelLinks;"
Print (Storage Get_Field E3_Link_Test Name All Count)
Set_Var E3_Next_Game Second
Call E3_Use_Game
Print Var E3_Level_Count
Set_Var E3_Next_Game First
Call E3_Use_Game
Print Var E3_Name
Print (Storage Get_Field E3_Cells Key 1:1:0 Map_Name)
Set_Var E3_X 0
Set_Var E3_Y 0
Call E3_Show_Tile
Print Var GE_Mode
Print Var T3_Name
Set_Var T3_Slice 1
Set_Var T3_X 1
Set_Var T3_Z 1
Set_Var T3_Paint_Tile Water
Call T3_Paint
Call E3_Show_Level
Call E3_Show_Tile
Print (Storage Get_Field T3_Cells Key 1:1:1 Tile)
Call E3_Show_Level
Set_Var E3_X 2
Call E3_Show_Tile
Print Var GE_Mode
Set_Var T3_Discard 1
Call E3_Show_Tile
Print Var GE_Mode
Call T3_Save
Call E3_Show_Level
Call E3_Key
Print (Storage Get_Field E3_Cells Key Var E3_Selected_Key Map_Name)
''')
    assert out==['Brick','','Brick','0','1','4','0','Level','Blocks','Tile3D','Blocks','Water','Level3D','Tile3D','First_Level_Map_2_0_0'],out
    out=run(folder,'''
Set_Var E3_Next_Game First
Call E3_Use_Game
Set_Var E3_X 0
Set_Var E3_Y 0
Set_Var E3_Z 1
Set_Var E3_Assign Blocks
Call E3_Assign_Map
Call E3_Save
Storage Execute_SQL "CREATE TEMP VIEW E3_All_Links AS SELECT 'All' AS Name,count(*) AS Count FROM Editor3D_LevelLinks;"
Print (Storage Get_Field E3_All_Links Name All Count)
Set_Var E3_Next_Game Second
Call E3_Use_Game
Set_Var E3_Name Level
Set_Var E3_Assign Blocks
Call E3_Assign_Map
Call E3_Save
Print Var E3_Level_Count
Set_Var E3_Next_Game First
Call E3_Use_Game
Print (Storage Get_Field E3_Cells Key 0:0:1 Map_Name)
Print Var E3_Level_Count
''')
    assert out==['6','1','Blocks','1'],out
    out=run(folder,'''Call TE_New
Set_Var TE_X 0
Set_Var TE_Y 0
Set_Var TE_Paint_Sprite red_100
Call TE_Paint
Set_Var Draft (World Export_Level)
Set_Var TE_Dirty 0
Call LE_New
Set_Var LE_Dirty 0
Storage Set_Field Editor_Games Name First Name First
Set_Var GE_Selected First
Call GE_Open
Graphics Add_Window Main "3D editor integration" 1200 800
Graphics Set_GUI_Docking True
Graphics Set_GUI_Editor_Mode True
Graphics Set_GUI_Visible True
Call GE_Show_Level3D
Call LE_Workspace
Graphics Render
Graphics Update
Print Var GE_Mode
Call E3_Show_Tile
Call LE_Workspace
Graphics Render
Graphics Update
Print Var GE_Mode
Set_Var Callback_Value -80
Call T3_Yaw_Changed
Set_Var Callback_Value 65
Call T3_Pitch_Changed
Call T3_Input
Print Var T3_Yaw
Print Var T3_Pitch
Call E3_Show_Level
Call LE_Workspace
Graphics Render
Graphics Update
Call GE_Show_Level
Call LE_Workspace
Graphics Render
Graphics Update
Print Var GE_Mode
If Var Draft == (World Export_Level) { Print WORLD_PRESERVED }
''')
    assert out==['Level3D','Tile3D','-80','65','Level','WORLD_PRESERVED'],out
    out=run(folder,'''Storage Execute_SQL "DELETE FROM T3_Cells;"
Set_Var T3_X 2
Set_Var T3_Z 2
Set_Var T3_Slice 1
Set_Var T3_Brush Brick
Set_Var T3_Button Left
Call T3_Paint_Activate
Call T3_Tool_Apply
Print (Storage Get_Field T3_Cells Key 2:1:2 Tile)
Set_Var T3_Brush Water
Call T3_Inspect_Activate
Call T3_Tool_Apply
Print Var T3_Brush
Call T3_Navigate_Activate
Call T3_Tool_Apply
Print (Storage Get_Field T3_Cells Key 2:1:2 Tile)
Call T3_Erase_Activate
Call T3_Tool_Apply
Print (Storage Get_Field T3_Cells Key 2:1:2 Tile)
Set_Var E3_Assign Blocks
Call E3_Place_Activate
Call E3_Tool_Apply
Call E3_Key
Print (Storage Get_Field E3_Cells Key Var E3_Selected_Key Map_Name)
Call E3_Navigate_Activate
Call E3_Tool_Apply
Print (Storage Get_Field E3_Cells Key Var E3_Selected_Key Map_Name)
Call E3_Remove_Activate
Call E3_Tool_Apply
Print (Storage Get_Field E3_Cells Key Var E3_Selected_Key Map_Name)
''')
    assert out==['Brick','Brick','Brick','','Blocks','Blocks'],out
    out=run(folder,'''Print Var E3_Allow_Diagonals
Print Var E3_Allow_Free_Placement
Set_Var Callback_Value 1
Call E3_Diagonals_Changed
Call E3_Free_Placement_Changed
Print Var T3_Dirty
''')
    assert out==['0','0','0'],out
    out=run(folder,'''Print Var E3_Allow_Diagonals
Print Var E3_Allow_Free_Placement
Set_Var Callback_Value 0
Call E3_Diagonals_Changed
Call E3_Free_Placement_Changed
Run Utilities/Game_Editor/Level_Editor_3D/Build_Settings
Print Var E3_Allow_Diagonals
Print Var E3_Allow_Free_Placement
''')
    assert out==['1','1','0','0'],out
    for source in [root/'Apps/Utility/Game_Editor/Appeal'/base/'Main.Appeal',root/'Apps/Utility/Game_Editor/Appeal'/base/'Tile_Map_Editor_3D/Main.Appeal',root/'Apps/Utility/Game_Editor/Appeal/Utilities/Game_Editor/Main.Appeal']:
        main=source.read_text(encoding='utf-8')
        needle='Run "Utilities/Game_Editor/Level_Editor_2D/Tile_Editor/Catalog"'
        main=main.replace(needle,f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'+needle)
        main=main.replace('Loop While Var TE_Open == 1','Set_Var E3_Ticks 0\nLoop While Var E3_Ticks < 3').replace('    Graphics Update','    Graphics Update\n    Set_Var E3_Ticks (Add Var E3_Ticks 1)')
        script.write_text(main,encoding='utf-8')
        result=subprocess.run([str(root/'Appeal.exe'),base+'/'+script.stem],cwd=root,capture_output=True,text=True,timeout=30)
        assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
    print('EDITOR_3D_TESTS_PASSED')
finally:script.unlink(missing_ok=True)
