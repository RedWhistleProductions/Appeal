"""Source/compiled behavior parity and compiler failure checks (no modules)."""
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXE = ROOT / "Appeal.exe"
if not EXE.exists():
    EXE = ROOT / "Appeal"


def invoke(*args):
    return subprocess.run([str(EXE), *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True, timeout=15)


with tempfile.TemporaryDirectory(prefix="compiler-", dir=ROOT / "Obj") as folder:
    project = pathlib.Path(folder)
    child = project / "Child.Appeal"
    returning = project / "Returning.Appeal"
    main = project / "Main.Appeal"
    compiled = project / "Main.AppealC"
    # Existing Run paths are resource-root/cwd based; absolute paths ensure
    # original/compiled comparison uses precisely the same dependencies.
    child.write_text('Print child\nReturn\nPrint unreachable\n')
    returning.write_text('Return_Value 7\nReturn\n')
    main.write_text(f'''# Comment with Run absent
Print "Run missing (Add 1 2)"
Print Run
Print (Multiply (Add 1 2) 4)
Set_Var X 0
Loop While Var X < 2 {{
    Set_Var X (Add Var X 1)
    Print Var X
    Run "{child.as_posix()}"
}}
Print(Run "{returning.as_posix()}")
Define_Function Repeat
    Run "{child.as_posix()}"
End_Function
Call Repeat
Print parent
Done
''')
    original = invoke(main)
    assert not original.stderr, original.stderr
    built = invoke("--compile", project)
    assert built.returncode == 0, built.stderr
    content = compiled.read_text()
    assert '"12"' in content, content
    assert '( Add Var X 1 )' in content, content
    assert 'Run missing (Add 1 2)' in content
    # The generated file must work with the original scripts unavailable.
    child.rename(project / "Child.saved")
    returning.rename(project / "Returning.saved")
    main.rename(project / "Main.saved")
    result = invoke(compiled)
    assert not result.stderr, result.stderr
    assert result.stdout == original.stdout, (original.stdout, result.stdout)

    # Explicit termination in an included script still stops its caller.
    child.write_text('Print stop\nDone\n')
    main.write_text(f'Run "{child.as_posix()}"\nPrint unreachable\n')
    stopped = project / "Stopped.AppealC"
    assert invoke("--compile", main, stopped).returncode == 0
    result = invoke(stopped)
    assert not result.stderr and result.stdout == "stop\n", result

    # Nested includes with function definitions, source Loop targets, and a
    # live Run expression in the loop condition all become self-contained.
    child.write_text('Set_Var X (Add Var X 1)\nReturn\n')
    returning.write_text('Return_Value Var X\nReturn\n')
    nested = project / "Nested.Appeal"
    nested.write_text('Define_Function Greeting\nPrint hello\nEnd_Function\nCall Greeting\n')
    main.write_text(f'''Define_Function Outer
Run "{nested.as_posix()}"
End_Function
Call Outer
Set_Var X 0
Loop While (Run "{returning.as_posix()}") < 2 "{child.as_posix()}"
Print Var X
Done
''')
    original = invoke(main)
    assert not original.stderr, original.stderr
    nested_output = project / "Nested.AppealC"
    built = invoke("--compile", main, nested_output)
    assert built.returncode == 0, built.stderr
    child.rename(project / "LoopChild.saved")
    returning.rename(project / "Condition.saved")
    nested.rename(project / "Nested.saved")
    result = invoke(nested_output)
    assert not result.stderr and result.stdout == original.stdout, (original, result)

    # Missing files, recursive/dynamic includes, bad constant expressions, and
    # attempts to overwrite input/output must fail without publishing output.
    for source in ['Run missing', f'Run "{main.as_posix()}"',
                   'Run Var Target', 'Print(Divide 1 0)']:
        main.write_text(source)
        output = project / "Failure.AppealC"
        failed = invoke("--compile", main, output)
        assert failed.returncode != 0 and failed.stderr, failed
        assert not output.exists()
    main.write_text('Print unchanged')
    assert invoke("--compile", main, main).returncode != 0
    assert main.read_text() == 'Print unchanged'
    assert invoke("--compile", main, stopped).returncode != 0

print("Script compiler tests passed")
