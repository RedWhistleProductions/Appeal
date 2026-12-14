# 1.0.0-beta.2 release checks - 2026-12-13

This release targets Windows x64 and Linux Mint 21.x / Ubuntu 22.04 amd64.

- Windows: 14 modules and 18 standard plugins rebuilt. Clean staged runtime loads every plugin without lifecycle errors; installed Game Editor opens a separate project.
- Windows Inno installer: temporary installation and installed executable launch passed; test installation removed with the uninstaller. The refreshed installer contains the Native GUI constructor export.
- Linux: all 14 modules and 18 standard plugins compiled against Ubuntu 22.04. Core preprocessor and named-list tests passed.
- Linux portable runtime: all plugins loaded; both graphics backends created real OpenGL contexts under Xvfb/software rendering; Game Editor installed from ZIP and opened a separate project.
- Linux .deb: installed in a fresh Ubuntu 22.04 runtime container using only declared runtime dependencies plus test tools. All plugins loaded; Network TCP/ECHO round trip passed; GTK App Browser remained open without startup errors. The startup probe terminates the test app after four seconds; it does not verify manual window closing or input.
- Windows Network test kit: loopback ECHO round trip passed.

The runtime includes Browser, Package Manager, App Browser and Storyboard. Game Editor is a separate app ZIP. All standard modules/plugins, including Network, ship in each full runtime/installer. FreeCAD and unfinished Kingdoms Unknown gameplay are excluded.

Mint desktop GPU drivers, keyboard/mouse/controller interaction, manual window closing and physical Windows-to-Mint networking still require user testing. Linux tests use containers and software rendering. The Windows installer is unsigned. Flatpak was not built or certified.

See [Mint installation and network testing](Linux_Mint_Testing.md). Earlier validation notes follow as historical records.

---

# Project-resource migration validation

Validated locally on Windows x64, 2026-11-27. These are unpublished candidates,
not certification of every game feature or platform.

## Passed

- Core and all 13 module bridges rebuilt; all 17 standard plugins rebuilt during
  the migration. Module/plugin repositories remain independent.
- `make -f Makefile test`: preprocessor integration and named-list memory.
- `python Tests/App_Packages_Tests.py`: app/script resource isolation, ZIP and
  wrapped TAR launches, persistent saves, install preservation, path rejection,
  project creation, module examples installation and terminal browsing.
- `python Tests/App_Workspace_Render_Tests.py`: native startup and rendered
  Browser, Package Manager and project-scoped Game Editor; traversable picker
  paths verified. Screenshots are in Tests/Artifacts.
- `python Tests/Release_Install_Tests.py Dist/Project_Resource_Release`:
  clean runtime, 13 modules and 17 plugins installed, every plugin loaded in a
  separate process, representative storage/world/graphics/mechanics commands,
  actual Game Editor ZIP installed and opened against a separate game project.
- Editor regressions: tile editor, catalog, stamp, palette, game editor, level
  editor, level links, level play, IDE, database editor, character editor, 3D
  editor, script compiler, Five Questions and Genre Arcade script tests.
  Screen Editor and both renderer tile-stamp native checks also passed.
- Fifteen available Kingdoms Unknown atlas image hashes matched the PNG files.
  Existing asset names and sprite-root-relative references were retained.

## Remaining release work

Kingdoms Unknown intentionally has no gameplay entry script. Its assets, story,
audio and database belong to Apps/Game/Kingdoms_Unknown. Use Game Editor with
`--project` to edit it; runnable packaging starts when its actual script exists.

Installers currently preserve existing installations rather than upgrading them.
Dependency resolution, remote catalogs, purchases, updates and uninstall flows
are not implemented by this migration. Native components need write access to
the engine folder. Local packages are trusted native/script code.

ZIP/TAR were exercised on Windows; other supported archive suffixes depend on
the system tar backend. Linux, Inno installer compilation/signing, FreeCAD
extension packaging and end-to-end gameplay release gates remain separate work.
Nothing was committed, pushed or published.
