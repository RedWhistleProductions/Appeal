"""Check placement uniqueness, empty cells, inverse lookup and repeat generation."""
from pathlib import Path
import json,shutil,subprocess,tempfile
ROOT=Path(__file__).resolve().parent.parent
APP=ROOT/'Apps/Game/Kingdoms_Unknown'
with tempfile.TemporaryDirectory(prefix='kingdom-world-',dir=ROOT/'Obj') as folder:
    project=Path(folder)
    (project/'Appeal').mkdir()
    shutil.copytree(APP/'Appeal/World_Map',project/'Appeal/World_Map')
    shutil.copy2(APP/'Appeal/Kingdom_Randomizer.Appeal',project/'Appeal/Kingdom_Randomizer.Appeal')
    (project/'App.json').write_text(json.dumps({'schema':'appeal.app.v1','id':'Kingdom_Test','type':'Game','entry':'Appeal/Main.Appeal'}))
    script=['Set_Var Test_World 0','Loop While Var Test_World < 64 {','Run Kingdom_Randomizer']
    script += [f'Print Var Kingdom_{i}_Position' for i in range(1,8)]
    script += [f'Print Var World_Position_{i}' for i in range(1,26)]
    script += ['Print Var World_Width','Print Var World_Height']
    script += [f'Print Var World_Tile_{i}_{field}' for i in range(1,26) for field in ['Kind','Terrain','Top','Bottom','Left','Right']]
    script += ['Set_Var Test_World (Add Var Test_World 1)','}','Done']
    (project/'Appeal/Main.Appeal').write_text('\n'.join(script)+'\n')
    def run(*args):
        result=subprocess.run([str(ROOT/'Appeal.exe'),*map(str,args)],cwd=ROOT,capture_output=True,text=True,timeout=30)
        assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
        return result.stdout
    run('--compile',project,project/'Appeal/Main.AppealC')
    for entry in [project,project/'Appeal/Main.AppealC']:
        values=run(entry).splitlines()
        stride=184
        assert len(values)==64*stride,len(values)
        slots={1,3,5,11,13,15,21,23,25}
        terrains=['Coast','Forest','Mountain','Plains','Desert','Islands','Ice']
        for start in range(0,len(values),stride):
            positions=list(map(int,values[start:start+7]));cells=list(map(int,values[start+7:start+32]))
            assert len(set(positions))==7 and set(positions)<=slots
            assert sorted(c for c in cells if c)==list(range(1,8))
            assert values[start+32:start+34]==['5','5']
            tiles=[values[start+34+i*6:start+34+(i+1)*6] for i in range(25)]
            for kingdom,position in enumerate(positions,1):
                assert cells[position-1]==kingdom
                assert tiles[position-1]==['Site',terrains[kingdom-1]]+[terrains[kingdom-1]]*4
            for i,tile in enumerate(tiles):
                if cells[i]==0:assert tile[0:2]==['Connector','']
                assert set(tile[2:])<=set(terrains)
                row,col=divmod(i,5)
                if col<4:assert tile[5]==tiles[i+1][4],(i,'horizontal')
                if row<4:assert tile[3]==tiles[i+5][2],(i,'vertical')
            assert sum(tiles[i-1][0]=='Connector' for i in slots)==2
    print('KINGDOM_RANDOMIZER_TESTS_PASSED: 128 generated worlds, source and compiled')
