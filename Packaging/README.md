# Appeal packaging

The canonical Windows app/component workflow is now:

```text
make -f Makefile
python Packaging/Build_Packages.py --output Dist/Project_Resource_Release
python Tests/Release_Install_Tests.py Dist/Project_Resource_Release
```

Use a fresh output directory for each build. The result contains a runtime ZIP,
individual module/plugin ZIPs, app ZIPs, a staging tree, and Packages.json.
The runtime includes all 14 modules and 18 platform-specific plugins, plus
Browser, Package Manager, App Browser and Storyboard. Example assets are kept
once under Resources/Examples. Install additional components/apps through either utility
or `Appeal.exe --install package.zip`. Nothing is published automatically.

`Windows/Build-Portable.ps1` invokes this builder. `Windows/Appeal.iss` consumes
its completed `Dist/Project_Resource_Release/Staging/Appeal` tree, so an Inno
installer includes the same native dependencies as the tested ZIP. Pass `/DPackageStage=<absolute staging path>` for another release directory.
Inno Setup compilation is a separate step; releases are currently unsigned.

The previous per-repository packaging recipes are legacy entry points. Use the
built component ZIPs with the common installer for the new top-level Modules,
Plugins and Extensions layout. User app projects install separately into the
app library; they are not copied into the engine's Resources folder.

Windows and Linux release checks are separate. Linux container validation does
not certify physical Mint desktop interaction or Flatpak packaging. See
[resource layout](../Docs/Resource_Layout.md) for storage, manifests, examples and
known release boundaries. The separate source archive script remains available;
review its contents before publishing a multi-repository source bundle.

The Windows installer offers an enabled-by-default, first-install checkbox to
associate `.apkg` with Appeal. The open command quotes both the executable and
package path. Uninstall removes Appeal's handler registration, and setup notifies
Windows that associations changed. Windows can still require a user choice if a
different default app was previously selected. This does not package development
projects; Kingdoms Unknown stays unpacked while it is being developed.

## Linux Mint 21.x release builds

`Linux/Dockerfile` uses Ubuntu 22.04, the Mint 21.x package base. Build the image
with `docker build -t appeal-release-mint21 -f Packaging/Linux/Dockerfile Packaging/Linux`.
Run `Linux/Build_Container.py` inside it with this checkout mounted read-only at
`/source` and a fresh output directory mounted at `/output`. It copies sources
into the disposable container, builds native dependencies and all components,
runs core tests, stages tar/component packages, generates a .deb with computed
shared-library dependencies, and runs the packaged-runtime tests under Xvfb.
The local `.deps` source caches for Box2D, Jolt, Mbed TLS, SQLite and ImGui must
be present. FreeCAD and unfinished game projects are excluded. The container
retains `/build` so a failed compilation can be resumed with `docker start -a`.
Use a fresh output/container for a fresh release; completed package directories
are never overwritten by the package builder.

`Linux/Build_Deb.py <package-output>` consumes the resulting staging tree; it
does not copy development checkouts or Windows binaries. The old Linux shell
recipes are legacy paths; use this tested builder for published installers.
See [Mint installation and desktop checks](../Docs/Linux_Mint_Testing.md).
The separate Network_Test_Kit is a manual two-machine echo test, independent
of the container's localhost validation.
