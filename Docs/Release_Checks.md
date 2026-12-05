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
