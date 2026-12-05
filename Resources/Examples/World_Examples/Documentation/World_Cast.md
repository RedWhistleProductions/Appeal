# Actors, characters, players and users

The World module bridge, Standard World plugin and diagnostic Test plugin share
the cast/profile API. Prefix commands below with `World`. Getters return values
for expressions such as `Print (World Get_Character_Control Lead)`.

## Ownership and casting

`Actor` derives from `Mutable_Entity`: its inherited name, transform and entity
ID describe its presence in the scene. Its mechanics flags, sprite sheets and
optional model are presets. Clone an actor to give another instance independent
placement. Multiple Characters may reference the same Actor, but then they share
that actor's world placement. Setting asset references does not load Graphics
assets or activate Mechanics sets; the host uses these presets to do that.

`Character` is the game role: name, numeric stats, an `Actor*` and a
`Character_Control*`. Changing the Actor pointer retains stats and control.
Every Character created through World starts with its own FSM in state `Idle`.

`Player` derives from `Character_Control`. It has a session-slot name, a
`User* User`, and a `Character* Character`. Possessing a different Character
returns the old Character to its own FSM without removing or moving its Actor.
Taking a Character from another Player clears that Player's character pointer.
One Player controls at most one Character; one Character has at most one Player.
Assigning a User changes the slot's profile without changing its Character.

`User` is the persistent identity: stable ID, display name and string settings.
Settings belong to the User ID, independently of player number, scene or game.
Use the same ID and profile directory in every game that should share them.
For example, `World Get_User_Setting (World Get_Player_User Player_2) Controls.Jump`
looks up the current slot owner's preference. The game must apply that setting
to Input, Graphics or other modules; these commands do not change device bindings.

The scene owns its actors, Characters and Players. Profiles live outside scenes.
Deleting an Actor nulls Character.Actor references. Deleting a Character releases
its Player. Deleting a Player restores AI, including after a suspended cutscene.
Clear/close/load/import invalidates scene-native borrowed pointers. Reloading a
User updates the same allocated User so existing Player.User pointers stay valid.
Unloading the plugin also invalidates User pointers.

## FSM and cutscenes

FSM transitions map `(current state, event)` to a new state. `Send_AI_Event`
returns `1` on transition and `0` for no match or when the FSM is suspended by
player/scripted control. Possession preserves the AI state and transitions.
Use `Set_AI_State` for explicit resets. State names are game-defined; the game
dispatches movement/behavior for those states in Appeal or a native callback.

`Begin_Cutscene Character Sequence` switches to Scripted control, remembers the
prior controller, and exposes the sequence name to the game. Use ordinary
World/Graphics/Mechanics operations to direct the live actor. `End_Cutscene`
restores the prior controller. Nesting cutscenes or changing possession/control
while a participating Character is in a cutscene is rejected before any handoff.
This provides control ownership; it does not yet parse or play a cinematic timeline.

`Update_Characters Delta` takes finite nonnegative elapsed seconds, respects the
scene pause/time scale and invokes the active controllers. The older `World Update`
command retains its existing behavior; it does not implicitly advance Characters.
Native `Player`, `FSM_Control`, and `Scripted_Control` have optional `On_Update`
callbacks. Without one they perform no per-frame work. Rebind callbacks after
loading a scene. Callbacks must not delete cast objects or replace/close the scene
during this iteration; schedule structural edits after the update.

## Persistence

`Save_User ID` explicitly saves current settings/name; `Load_User ID` reads them.
The default profile directory is `./Resources/Users`, independently of game-level
`Set_Paths`. Set `World Set_User_Path "shared directory"` for a location common to
separate games/installations. User IDs are encoded into filenames, so IDs cannot
escape the selected directory. Existing files are replaced only after staging a
complete profile file. No network sync or account authentication is implied.
The existing legacy `User_Setings` database remains a separate settings store.

World scene saves and `Export_Level` snapshots save actor presets, Characters,
stats, FSM state/transitions, Players, User IDs and active/suspended control links.
They do not embed user preferences. Loading resolves existing profiles first,
otherwise loads them from the shared directory. An unknown ID without a saved
profile becomes an empty identity; a corrupt saved profile is an error.
Scene loading never overwrites newer in-memory preferences with scene data.

World reads legacy snapshots (version 1) and writes version 2 with cast data.
The SQLite Storage plugin preserves the new payload in `Levels.Cast_Data` and
upgrades existing level registries when saving. Old scenes and databases remain
readable. Use the updated World and SQLite plugins together for version 2 saves.
Native function pointers/callbacks and arbitrary external controllers are not
serialized; saved cast controllers must be the built-in AI, Player or Scripted
objects. Null control is also preserved.

## Native SDK

Include `World_Plugin_API.h` or `World_Cast_API.h` for the native command exports
and `Get_Actor_Pointer`, `Get_Character_Pointer`, `Get_Player_Pointer`,
`Get_User_Pointer`. Resolve these from the Standard World plugin just like the
existing entity hooks. Bare class headers are `Actor.h`, `Character.h`, `Player.h`
and `User.h`; `World_Cast.h` supplies scene ownership and safe deletion helpers.
Native pointers are nullable and borrowed. For possession use `Player::Possess()`
rather than assigning only one side of the Player/Character relationship.

## Appeal command reference

All parameters are required. Empty strings (`""`) are valid where documented.
Unknown object names and invalid values raise errors. Missing settings, stats,
sprite roles and unset pointers return an empty string; missing mechanics flags
return `0`. Creation rejects duplicate/empty identities. Booleans are `0` or `1`.

| Command | Arguments (in order) | Behavior |
| --- | --- | --- |
| `Create_Actor` | `Name` | Create a mutable Actor entity with an allocated ID. |
| `Set_Actor_Mechanics` | `Name, Set, Enabled` | Set a named mechanics preset enable/unlock flag. |
| `Get_Actor_Mechanics` | `Name, Set` | Return the flag, or 0 if absent. |
| `Set_Actor_Sprite` | `Name, Role, Asset` | Set the asset reference for a named sprite role. |
| `Get_Actor_Sprite` | `Name, Role` | Return a sprite asset reference. |
| `Set_Actor_Model` | `Name, Asset` | Set the optional 3D model reference. |
| `Get_Actor_Model` | `Name` | Return the model reference. |
| `Create_Character` | `Name, Actor_Name` | Create a role with its own Idle FSM. Empty Actor_Name creates an uncast role. |
| `Delete_Character` | `Name` | Delete the role and release its Player; retain its Actor. |
| `Set_Character_Actor` | `Name, Actor_Name` | Select an existing Actor, or empty to detach. Preserve stats/control. |
| `Get_Character_Actor` | `Name` | Return the Actor name, or empty. |
| `Set_Character_Stat` | `Name, Stat, Value` | Set a game-defined finite numeric stat. |
| `Get_Character_Stat` | `Name, Stat` | Return numeric stat text, or empty if absent. |
| `Get_Character_Control` | `Name` | Return AI, Player, Scripted or None. |
| `Set_Character_Control` | `Name, Mode` | Select AI or None. Use possession/cutscene commands for the other kinds. |
| `Set_AI_State` | `Name, State` | Set a nonempty FSM state. |
| `Get_AI_State` | `Name` | Return the FSM state, even while suspended. |
| `Add_AI_Transition` | `Name, From, Event, To` | Add/replace the From + Event -> To transition. |
| `Send_AI_Event` | `Name, Event` | Return 1 if active AI transitions; otherwise 0. |
| `Begin_Cutscene` | `Name, Sequence` | Suspend current control for a named scripted sequence. |
| `End_Cutscene` | `Name` | Restore the controller held before the cutscene. |
| `Get_Character_Sequence` | `Name` | Return the active sequence name, or empty. |
| `Update_Characters` | `Delta` | Advance active native controller callbacks by elapsed seconds; respect pause/time scale. |
| `Set_User_Path` | `Path` | Choose the shared profile directory, independently of Set_Paths. |
| `Create_User` | `ID, Name` | Create an in-memory profile with a stable ID and display name. |
| `Load_User` | `ID` | Read a saved profile, preserving existing User pointer addresses. |
| `Save_User` | `ID` | Persist the user name/settings in the shared directory. |
| `Set_User_Setting` | `ID, Key, Value` | Set a string preference for a User ID; call Save_User to persist it. |
| `Get_User_Setting` | `ID, Key` | Return a preference, or empty if absent. |
| `Set_User_Name` | `ID, Name` | Change the profile display name while retaining its stable ID. |
| `Get_User_Name` | `ID` | Return the profile display name. |
| `Create_Player` | `Name, User_ID` | Create a session slot attached to an existing User ID; empty means no User. |
| `Delete_Player` | `Name` | Delete the slot and replace its active/suspended control with AI. |
| `Set_Player_User` | `Name, User_ID` | Assign an existing profile, or empty to detach. Retain possession. |
| `Get_Player_User` | `Name` | Return the profile ID, or empty. |
| `Possess_Character` | `Name, Character_Name` | Handoff control to a role. Empty Character_Name releases to AI. |
| `Get_Player_Character` | `Name` | Return the possessed role name, including while suspended in a cutscene. |
| `Get_Character_Player` | `Name` | Return the owning player slot, including a suspended cutscene owner. |

See `Resources/Examples/World_Examples/Appeal/Examples/World/Character_Control.Appeal` for a runnable
headless example. The asset references in it are illustrative; loading/rendering
them is a separate host step.
