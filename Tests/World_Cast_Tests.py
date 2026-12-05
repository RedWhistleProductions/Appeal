"""Exercise the real World bridge/plugins, profiles, FSM and Storage snapshots."""
from pathlib import Path
from contextlib import closing
import os
import sqlite3
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'Resources/Examples/Getting_Started/Appeal/Test' / ('World_Cast_' + uuid.uuid4().hex + '.Appeal')


def run(folder, body, error=None):
    SCRIPT.write_text(
        'Add_Dynamic_Module World Appeal_Standard_World\n'
        'Add_Dynamic_Module Storage Appeal_SQLite_Storage\n'
        f'World Set_Paths "{folder.as_posix()}/Resources"\n'
        f'World Set_User_Path "{folder.as_posix()}/Shared_Users"\n'
        f'Storage Set_Paths "{folder.as_posix()}/Resources"\n'
        + body + '\nDone\n', encoding='utf-8')
    result = subprocess.run(
        [str(ROOT / 'Appeal.exe'), 'Test/' + SCRIPT.stem], cwd=ROOT,
        env=dict(os.environ, APPEAL_RESOURCE_FOLDER=str(ROOT / 'Resources')),
        capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, (result.stdout, result.stderr)
    if error:
        assert error in result.stderr, (result.stdout, result.stderr)
    else:
        assert not result.stderr, (result.stdout, result.stderr)
    return result.stdout.strip().splitlines()


try:
    with tempfile.TemporaryDirectory(prefix='World_Cast_', dir=ROOT / 'Tests') as temp:
        folder = Path(temp)
        assert run(folder, '''
World Create_User Billy "Billy's profile"
World Set_User_Setting Billy Controls.Jump Space
World Set_User_Setting Billy Accessibility.Captions 1
World Save_User Billy
World Create_User Guest Guest
World Save_User Guest
World Create Party
World Create_Actor Explorer
World Set_Actor_Mechanics Explorer Walk 1
World Set_Actor_Mechanics Explorer Fly 0
World Set_Actor_Sprite Explorer Idle "sheet with spaces.png"
World Set_Actor_Model Explorer explorer.glb
World Create_Actor Guide
World Set_Position Explorer 10 20 0
World Clone_Entity Explorer Alternate
World Create_Character Lead Explorer
World Create_Character Friend Guide
World Set_Character_Stat Lead Health 100.25
World Set_Character_Stat Friend Health 20
World Create_Player Player_1 Billy
World Create_Player Player_2 Guest
World Possess_Character Player_1 Lead
World Possess_Character Player_1 Friend
Print (World Get_Character_Control Lead)
Print (World Get_Character_Control Friend)
Print (World Get_Character_Stat Lead Health)
World Add_AI_Transition Lead Idle Party_Moved Follow
Print (World Send_AI_Event Lead Party_Moved)
Print (World Get_AI_State Lead)
Print (World Send_AI_Event Lead Unknown)
World Set_Character_Actor Lead Alternate
World Possess_Character Player_2 Friend
Print (World Get_Player_Character Player_1)
World Set_Player_User Player_2 Billy
Print (World Get_User_Setting (World Get_Player_User Player_2) Controls.Jump)
World Begin_Cutscene Friend Opening
Print (World Get_Character_Control Friend)
Print (World Get_Character_Player Friend)
Print (World Get_Character_Sequence Friend)
World Move Guide 5 0 0
World Update_Characters 0.016
World Save Party
Storage Use Cast_Game
Storage Save_Level Party (World Export_Level)
Print (World Get_Actor_Mechanics Explorer Walk)
Print (World Get_Actor_Mechanics Explorer Fly)
Print (World Get_Actor_Sprite Explorer Idle)
Print (World Get_Actor_Model Explorer)
Print CAST_SAVED
''') == ['AI', 'Player', '100.25', '1', 'Follow', '0', '', 'Space',
          'Scripted', 'Player_2', 'Opening', '1', '0', 'sheet with spaces.png',
          'explorer.glb', 'CAST_SAVED']

        # A fresh interpreter reconstructs the cast and lazily loads shared users.
        assert run(folder, '''
Storage Use Cast_Game
World Import_Level (Storage Load_Level Party)
Print (World Get_Player_User Player_2)
Print (World Get_User_Setting Billy Controls.Jump)
Print (World Get_User_Name Billy)
Print (World Get_Character_Control Friend)
World End_Cutscene Friend
Print (World Get_Character_Control Friend)
Print (World Get_Player_Character Player_2)
Print (World Get_Character_Actor Lead)
Print (World Get_Character_Stat Lead Health)
Print (World Get_Character_Stat Friend Health)
Print (World Get_AI_State Lead)
World Set_AI_State Lead Idle
Print (World Send_AI_Event Lead Party_Moved)
World Possess_Character Player_2 Lead
Print (World Get_Character_Control Friend)
World Load Party
World End_Cutscene Friend
Print (World Get_Character_Control Friend)
World Create Another_Game
World Create_Player Player_2 Billy
Print (World Get_User_Setting (World Get_Player_User Player_2) Controls.Jump)
World Set_User_Setting Billy Controls.Jump Enter
World Save_User Billy
World Clear_Scene Another_Game
Print (World Get_User_Setting Billy Controls.Jump)
''') == ['Billy', 'Space', "Billy's profile", 'Scripted', 'Player', 'Friend',
          'Alternate', '100.25', '20', 'Follow', '1', 'AI', 'Player', 'Space', 'Enter']

        assert run(folder, '''
World Load_User Billy
World Create Third_Game
World Create_Player Player_1 Billy
Print (World Get_User_Setting (World Get_Player_User Player_1) Controls.Jump)
''') == ['Enter']

        # Cutscene reservations reject handoff without disturbing possession.
        run(folder, '''World Load Party
World Possess_Character Player_2 Lead
''', error='End the cutscene before changing possession')

        # Loading a saved scene must not overwrite newer profile preferences.
        assert run(folder, '''World Load Party
Print (World Get_User_Setting Billy Controls.Jump)
World Delete_Player Player_2
World End_Cutscene Friend
Print (World Get_Character_Control Friend)
World Delete_Entity Guide
Print (World Get_Character_Actor Friend)
Print DETACHED
''') == ['Enter', 'AI', '', 'DETACHED']

        # Upgrade a pre-cast level registry in place and retain existing levels.
        database = folder / 'Resources/Storage/Cast_Game.appealdb'
        with closing(sqlite3.connect(database)) as db:
            db.execute("UPDATE Levels SET Format_Version=1, Cast_Data='' WHERE Name='Party'")
            db.execute('ALTER TABLE Levels DROP COLUMN Cast_Data')
            db.commit()
        assert run(folder, '''Storage Use Cast_Game
World Import_Level (Storage Load_Level Party)
World Create_Character New_Role Explorer
Storage Save_Level Upgraded (World Export_Level)
World Close_Scene Party
World Import_Level (Storage Load_Level Upgraded)
Print (World Get_Character_Control New_Role)
Print (World Get_Actor_Model Explorer)
''') == ['AI', 'explorer.glb']
        print('WORLD_CAST_SCRIPT_TESTS_PASSED')
finally:
    SCRIPT.unlink(missing_ok=True)
