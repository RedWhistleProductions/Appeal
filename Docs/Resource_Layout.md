# App-owned resources and installation layout

Appeal (called Bananas for games) is one runtime. Games and utilities are separate
projects, not resource subdirectories of the engine. The executable locates its
installation independently of the working directory.

```text
Appeal/
  Appeal.exe
  Modules/Appeal_Module_Graphics/
  Plugins/Graphics/Appeal_SDL2_Legacy_OpenGL_Graphics/
  Extensions/FreeCAD/
  Resources/Examples/
    Getting_Started/Documentation/
    Graphics_Examples/Documentation/
  Apps/Utility/Browser/
  Apps/Utility/Package_Manager/

Any project location/
  App.json
  Appeal/
  Graphics/
  Audio/Music/
  Audio/SFX/
  Storage/
  Story/
```

The development checkout groups independent project repositories under
`Apps/Game`, `Apps/Utility`, and `Apps/Other`. Modules, plugins, and extensions
retain their independent Git repositories. No migration commits or pushes are
made automatically. Existing script namespaces inside each app are retained for
compatibility, for example `Appeal/Utilities/Game_Editor/Main.Appeal`.

Each app owns its authoring assets under `<app>/Assets/`; keep source models,
textures, native project files, provenance, and asset validation helpers together
there. Game Editor's actor and wardrobe sources live in
`Apps/Utility/Game_Editor/Assets/`. Runtime-ready copies remain in the app's
`Graphics/` and other resource folders. Do not create a shared engine-root
`Assets/` folder for app content.

## App manifests and launch

```json
{
  "schema": "appeal.app.v1",
  "id": "My_Game",
  "name": "My Game",
  "type": "Game",
  "entry": "Appeal/Main.Appeal",
  "version": "0.1.0"
}
```

Type is Game, Utility, or Other. Entry is relative to the app folder. When entry
is omitted or empty, Appeal uses `Appeal/Main.Appeal`. ZIPs and app folders without
App.json can also use this convention; they derive an app ID from their name and
install as type Other. Use a manifest for a stable ID and Game/Utility category.
Explicit entries still take precedence, including entries in nested folders.
All new app scripts belong under Appeal; `Run World/Generation/Setup` resolves
`Appeal/World/Generation/Setup.Appeal` from the app's script root. App resource
paths and atlas image references remain relative; no drive letter or engine
installation path belongs in the project. Sprite paths remain relative to
Graphics/Sprites. A JSON atlas and its neighboring image can move with their trade
folder. Moving an already-imported image *within* a project still needs database
path updates; this migration preserves the existing sprite-root-relative names.

```text
Appeal.exe Apps/Utility/Browser
Appeal.exe Apps/Utility/Game_Editor
Appeal.exe Apps/Utility/Game_Editor --project Apps/Game/Kingdoms_Unknown
Appeal.exe My_Game.zip
Appeal.exe --install My_Game.zip
Appeal.exe --package My_Game My_Game.zip
Appeal.exe --new Game "New Game"
Appeal.exe --browse
Appeal.exe --compile My_Game
```

Running Appeal without arguments opens Browser. Browser supports traversable GUI
selection, typed paths, opening apps in separate processes, installing packages,
opening projects in Game Editor, and opening documents/media in the OS viewer.
`--browse` provides terminal folder navigation, numbered selection, open, edit,
and install commands. An app cannot overwrite Browser's globals, callbacks or
loaded modules because it runs in a separate process.

ZIP and TAR extraction are runtime-tested on Windows using the system tar backend.
TAR.GZ, XZ and 7z reading depends on that backend's installed format support.
ZIP creation uses Windows system tar or `zip` on Linux. Linux changes are source
updates and have not been certified by this Windows validation run.

## Writable state and project editing

Installed apps default to the user's local Appeal data folder under Apps/type/id.
On Windows this is `%LOCALAPPDATA%/Appeal/Apps`. `APPEAL_APPS_FOLDER` overrides it.
`APPEAL_DATA_FOLDER` overrides the cache/profile root; `APPEAL_HOME` overrides the
engine installation for embedding and tests.

Direct archive launches extract into a managed cache. Packaged and installed apps
seed Storage into a persistent `AppData/<id>/Storage` profile only when a file
is absent. Re-extraction and reinstall-source changes do not replace existing
user save files. Developer project folders outside the installed library use
local Storage. Explicit `--project` editing always writes into that project's
Storage and uses its graphics/audio while loading editor code from the editor app.

Game Editor's Project folders dialog creates new project folders and opens a
selected project's App.json in a separate editor session. Existing drafts remain
in their original session. The old game registry remains available as a library
within the current project; switching projects is now explicit. The original
editor database was retained in Game Editor and copied into Kingdoms Unknown to
preserve its existing catalog/level data during migration.

Kingdoms Unknown now has an Appeal/Main.Appeal game entry, a game-drawn
character/trade selector and a reusable Kingdom_Randomizer.Appeal. It places
seven kingdom IDs onto nine odd-row/odd-column sites in a 5x5 world, fills the
other tiles with matching four-edge connectors, and assigns the
player a home kingdom. Internal kingdom/town maps and procedural story generation
are future work. Its resource folders are ready for incoming authored assets. Future
package builds include this runnable prototype; the earlier migration candidates
predate the entry script. The game remains the integration test for Bananas.

## Module and plugin packages

Components use Package.json with schema appeal.package.v1, id, type (Module,
Plugin, Extension), and version. Plugins also name their module (e.g. Graphics).
A module can name its local examples folder through `examples: Graphics_Examples`.
Installing it copies that self-contained folder into Resources/Examples. Examples
include runnable scripts, resources, and module documentation.

Package Manager Utility, Browser and `--install` share the same implementation.
App and component installs stage their files before completing. Existing
installations are preserved and reported as already installed; version upgrades,
remote storefront/catalog retrieval and purchase/download flows remain future
work. Module/extension installation needs write access to the engine folder.
The legacy Package module's directory-package API remains available separately.

## Release candidates

`python Packaging/Build_Packages.py` creates a local runtime ZIP, thirteen module
ZIPs, seventeen plugin ZIPs, and runnable app ZIPs under a fresh Dist folder. The
runtime includes Browser and Package Manager plus their bootstrap modules/plugins.
Individual plugin dependencies ship beside the plugin; the loader searches there
and in Appeal's runtime folder. Git metadata, build objects and .deps trees are
excluded from packaged projects. Nothing is published by the builder.

The current FreeCAD extension has a manifest and migrated repository but is not
part of the automated native component release set; its separate FreeCAD runtime
integration still needs its existing extension-specific packaging validation.
