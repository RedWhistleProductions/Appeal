"""Four-edge variant filtering and actual tile-art loading on an isolated app."""
from pathlib import Path
import subprocess,tempfile,shutil,json,os
ROOT=Path(__file__).resolve().parent.parent
APP=ROOT/'Apps/Game/Kingdoms_Unknown'
with tempfile.TemporaryDirectory(prefix='kingdom-art-',dir=ROOT/'Obj') as folder:
    project=Path(folder);shutil.copytree(APP/'Appeal/World_Map',project/'Appeal/World_Map')
    shutil.copy2(APP/'Appeal/Kingdom_Randomizer.Appeal',project/'Appeal/Kingdom_Randomizer.Appeal')
    (project/'Graphics/Sprites/Examples').mkdir(parents=True)
    shutil.copy2(APP/'Graphics/Sprites/Examples/Transparent.png',project/'Graphics/Sprites/Examples/Transparent.png')
    (project/'App.json').write_text(json.dumps({'schema':'appeal.app.v1','id':'Art_Test','type':'Game','entry':'Appeal/Main.Appeal'}))
    lines=['Add_Dynamic_Module Graphics Appeal_SDL2_Legacy_OpenGL_Graphics','Add_Dynamic_Module Storage Appeal_SQLite_Storage','Graphics Add_Window Main "Terrain image test" 320 240','Graphics Set_GUI_Visible False','Storage Open_Memory World_Terrain','Storage Use World_Terrain','Run World_Map/Art']
    def register(id,file,kind='Connector',top='Forest',bottom='Coast',left='Desert',right='Plains'):
        fields={'ID':id,'File':file,'Kind':kind,'Top':top,'Bottom':bottom,'Left':left,'Right':right,'Width':'64','Height':'64','Frame':'0','Set':'Base'}
        return [f'Set_Var WM_Image_{k} {v}' for k,v in fields.items()]+['Call WM_Register_Image']
    lines+=register('A','A.png')+register('B','B.png')+register('Wrong','Wrong.png',right='Ice')+register('Site','Site.png',kind='Site')+register('Disabled','Disabled.png')
    lines+=['Storage Set_Field World_Terrain_Images ID Disabled Enabled 0']
    for edge,value in [('Kind','Connector'),('Top','Forest'),('Bottom','Coast'),('Left','Desert'),('Right','Plains')]:lines+=[f'Storage Set_Field WM_Art_Request Name {edge} Value {value}']
    lines+=['Set_Var Test_Draw 0','Loop While Var Test_Draw < 32 {','Call WM_Select_Image','Print Var WM_Image_Count','Print Var WM_Image_File','Set_Var Test_Draw (Add Var Test_Draw 1)','}']
    lines+=['Storage Set_Field WM_Art_Request Name Right Value Mountain','Call WM_Select_Image','Print Var WM_Image_Count','Print Var WM_Image_File','Storage Execute_SQL "DELETE FROM World_Terrain_Images;"','Run Kingdom_Randomizer']
    for i in range(1,26):
        lines+=register('Tile'+str(i),'Examples/Transparent.png',kind=f'Var World_Tile_{i}_Kind',top=f'Var World_Tile_{i}_Top',bottom=f'Var World_Tile_{i}_Bottom',left=f'Var World_Tile_{i}_Left',right=f'Var World_Tile_{i}_Right')
    lines+=['Call WM_Choose_Images','Print Var WM_Missing_Images']
    for i in range(1,26):lines+=[f'Print Var World_Tile_{i}_Image_Loaded',f'Print Var World_Tile_{i}_Image']
    lines+=['Storage Close World_Terrain','Graphics Close_All','Done']
    (project/'Appeal/Main.Appeal').write_text('\n'.join(lines)+'\n')
    env=dict(os.environ,APPEAL_HOME=str(ROOT),APPEAL_DATA_FOLDER=str(project/'User'))
    result=subprocess.run([str(ROOT/'Appeal.exe'),str(project)],cwd=ROOT,env=env,capture_output=True,text=True,timeout=40)
    assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
    values=result.stdout.splitlines()
    for i in range(0,64,2):assert values[i]=='2' and values[i+1] in ['A.png','B.png'],values[i:i+2]
    assert values[64:67]==['0','','0'],values[64:67]
    assert len(values)==117,len(values)
    for i in range(67,117,2):assert values[i:i+2]==['1','Examples/Transparent.png'],values[i:i+2]
    print('KINGDOM_TERRAIN_ART_TESTS_PASSED: edge/kind filtering, variants, disabled/missing matches, 25 loaded tiles')
