"""Exercise App Browser event/selection/launch through the real Appeal host."""
import json, os, pathlib, subprocess, tempfile
root = pathlib.Path(__file__).resolve().parents[1]
module = root / "Modules/Appeal_Module_Native_GUI"
suffix = ".dll" if os.name == "nt" else ".so"
subprocess.run(["g++", "-shared", *([] if os.name == "nt" else ["-fPIC"]), str(module / "Test/main.cpp"), "-o", str(module / ("Test/Test" + suffix))], check=True)
with tempfile.TemporaryDirectory(prefix="native-gui-", dir=root / "Obj") as temporary:
    folder = pathlib.Path(temporary)
    fixture = folder / "Fixture"
    (fixture / "Appeal").mkdir(parents=True)
    marker = folder / "launched.txt"
    (fixture / "App.json").write_text(json.dumps({"schema": "appeal.app.v1", "id": "Native_GUI_Test", "name": "Native GUI test", "type": "Other", "entry": "Appeal/Main.Appeal"}))
    (fixture / "Appeal/Main.Appeal").write_text(f'Add_Dynamic_Module Files Appeal_Standard_Files\nFiles Write_All "{marker.as_posix()}" "LAUNCHED"\nDone\n')
    app = root / "Apps/Utility/App_Browser/Appeal/Utilities/App_Browser"
    startup = (app / "App_Browser.Appeal").read_text().replace("Return", "")
    script = (app / "Main.Appeal").read_text()
    lines = [line for line in script.splitlines() if "Add_Dynamic_Module Native_GUI" not in line]
    script = "\n".join(lines).replace("Run Utilities/App_Browser/App_Browser", "Add_Dynamic_Module Native_GUI Test\n" + startup)
    entry = folder / "Main.Appeal"
    entry.write_text(script)
    env = dict(os.environ, NATIVE_GUI_TEST_APP=fixture.as_posix(), NATIVE_GUI_TEST_ROOT=(root / "Apps").as_posix())
    result = subprocess.run([str(root / ("Appeal.exe" if os.name == "nt" else "Appeal")), str(entry)], env=env, capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stdout + result.stderr
    assert marker.exists() and marker.read_text() == "LAUNCHED", result.stdout + result.stderr
print("NATIVE_GUI_APP_BROWSER_PASSED")
