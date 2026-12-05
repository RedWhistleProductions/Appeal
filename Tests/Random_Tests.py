"""Exercise inclusive core Random draws in source and compiled scripts."""
from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parent.parent
EXE=ROOT/'Appeal.exe'
if not EXE.exists():EXE=ROOT/'Appeal'
with tempfile.TemporaryDirectory(prefix='random-',dir=ROOT/'Obj') as folder:
    source=Path(folder)/'Main.Appeal';compiled=source.with_suffix('.AppealC')
    source.write_text('''Set_Var I 0
Loop While Var I < 512 {
    Print (Random -1 1)
    Print (Random 10 -10)
    Print (Random -2147483648 2147483647)
    Set_Var I (Add Var I 1)
}
Print (Random -2147483648 -2147483648)
Print (Random 2147483647 2147483647)
Done
''')
    def run(*args):
        result=subprocess.run([str(EXE),*map(str,args)],cwd=ROOT,capture_output=True,text=True,timeout=15)
        assert result.returncode==0 and not result.stderr,(result.stdout,result.stderr)
        return result.stdout
    run('--compile',source,compiled)
    assert 'Random' in compiled.read_text(),'Random must not be constant folded'
    for path in [source,compiled]:
        values=list(map(int,run(path).splitlines()))
        assert len(values)==1538
        assert values[-2:]==[-2147483648,2147483647]
        samples=values[:-2]
        assert all(-1<=n<=1 for n in samples[0::3])
        assert all(-10<=n<=10 for n in samples[1::3])
        assert all(-2147483648<=n<=2147483647 for n in samples[2::3])
    print('RANDOM_TESTS_PASSED')
