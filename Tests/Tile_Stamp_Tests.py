"""Multi-cell stamps: relative atlas import, atomic bounds, alpha, layers and fresh-process saves."""
from pathlib import Path
import tempfile,subprocess,shutil,json,uuid
root=Path(__file__).resolve().parent.parent;base='Utilities/Game_Editor/Level_Editor_2D/Tile_Editor'
script=root/'Apps/Utility/Game_Editor/Appeal'/base/('Stamp_Test_'+uuid.uuid4().hex+'.Appeal')
def run(folder,body):
 script.write_text('Add_Dynamic_Module Graphics Appeal_SDL2_Legacy_OpenGL_Graphics\nAdd_Dynamic_Module Files Appeal_Standard_Files\nAdd_Dynamic_Module Storage Appeal_SQLite_Storage\nAdd_Dynamic_Module World Appeal_Standard_World\n'+f'Storage Set_Paths "{folder.as_posix()}"\nFiles Set_Paths "{folder.as_posix()}"\nGraphics Set_Paths "{folder.as_posix()}"\n'+f'Run {base}/Catalog\nRun {base}/Editor\n'+body+'\nGraphics Close_All\nStorage Close Tile_Editor\nDone\n')
 result=subprocess.run([str(root/'Appeal.exe'),base+'/'+script.stem],cwd=root,capture_output=True,text=True,timeout=45)
 assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
 return result.stdout.strip().splitlines()
try:
 with tempfile.TemporaryDirectory(prefix='Tile_Stamp_',dir=root/'Tests') as temp:
  folder=Path(temp)/'Apps/Game/Relocated_App';images=folder/'Graphics/Sprites/Trade/Buildings';images.mkdir(parents=True)
  shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples/Place_Holder_Tiles.png',images/'Building.png')
  examples=folder/'Graphics/Sprites/Examples';examples.mkdir();shutil.copyfile(root/'Resources/Examples/Getting_Started/Graphics/Sprites/Examples/Transparent.png',examples/'Transparent.png')
  atlas={'schema':'bananas.sprite-atlas.v1','image':'Building.png','size':{'w':704,'h':1024},'grid':{'cell_width':64},'sprites':{'Building':{'rect':{'x':0,'y':0,'w':192,'h':128},'kind':'region'},'Empty':{'rect':{'x':640,'y':0,'w':64,'h':128},'kind':'region'},'Part':{'rect':{'x':192,'y':0,'w':64,'h':64},'kind':'tile'}}}
  (images/'Building.json').write_text(json.dumps(atlas))
  out=run(folder,'''Storage Execute_SQL "CREATE TEMP VIEW Stamp_Count AS SELECT 'All' AS Name,count(*) AS Count FROM Editor_Stamps;"
Print (Storage Get_Field Stamp_Count Name All Count)
Set_Var TE_Default Transparent
Call TE_New
Set_Var TE_Stamp_Mode 1
Set_Var TE_Left_Stamp Trade/Buildings/Building/Building
Set_Var TE_Right_Stamp Trade/Buildings/Building/Empty
Set_Var TE_Right_Down 0
Set_Var TE_Middle_Down 0
Set_Var TE_X 2
Set_Var TE_Y 3
Call TE_Apply_Brush
Print (Storage Get_Field Sprites Name (World Get_Tile Map 2 3 Name) Frame)
Print (Storage Get_Field Sprites Name (World Get_Tile Map 4 4 Name) Frame)
Print (World Get_Tile Map 5 4 Name)
Set_Var TE_X 6
Call TE_Apply_Brush
Print (World Get_Tile Map 6 3 Name)
Set_Var Before (World Export_Level)
Set_Var TE_X 15
Set_Var TE_Y 11
Call TE_Stamp_Place
If Var Before == (World Export_Level) { Print BOUNDS_ATOMIC }
Set_Var TE_Right_Down 1
Set_Var TE_X 0
Set_Var TE_Y 0
Set_Var TE_Dirty 0
Call TE_Stamp_Place
Print Var TE_Dirty
Print (World Get_Tile Map 0 0 Name)
Set_Var TE_Stamp_Skip_Empty 0
Call TE_Stamp_Place
Print (Storage Get_Field Sprites Name (World Get_Tile Map 0 0 Name) Frame)
Print (Storage Get_Field Sprites Name (World Get_Tile Map 0 1 Name) Frame)
Set_Var TE_Right_Down 0
Call TE_Add_Layer
Set_Var TE_X 1
Set_Var TE_Y 1
Call TE_Stamp_Place
Print (Storage Get_Field Sprites Name (World Get_Tile 1 1 1 Name) Frame)
Print (World Get_Tile Map 1 1 Name)
Set_Var TE_Name Stamp_Save
Call TE_Save_Map
''')
  assert out==['2','0','13','Transparent','Transparent','BOUNDS_ATOMIC','0','Transparent','10','21','0','Transparent'],out
  out=run(folder,'''Set_Var TE_Name Stamp_Save
Call TE_Load_Map
Print Var TE_Layer_Count
Print (Storage Get_Field Sprites Name (World Get_Tile Map 4 4 Name) Frame)
Print (Storage Get_Field Sprites Name (World Get_Tile 1 3 2 Name) Frame)
Print Var TE_Dirty
''')
  assert out==['2','13','13','0'],out
  # A disappearing source cannot leave a partial stamp.
  (images/'Building.png').unlink()
  out=run(folder,'''Set_Var TE_Default Transparent
Call TE_New
Set_Var Before (World Export_Level)
Set_Var TE_Left_Stamp Trade/Buildings/Building/Building
Set_Var TE_Right_Down 0
Set_Var TE_X 0
Set_Var TE_Y 0
Call TE_Stamp_Place
If Var Before == (World Export_Level) { Print MISSING_SOURCE_ATOMIC }
''')
  assert out==['MISSING_SOURCE_ATOMIC'],out
  print('TILE_STAMP_TESTS_PASSED')
finally:script.unlink(missing_ok=True)
