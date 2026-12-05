# Appeal packaging

The canonical Windows app/component workflow is now:

```text
make -f Makefile
python Packaging/Build_Packages.py --output Dist/Project_Resource_Release
python Tests/Release_Install_Tests.py Dist/Project_Resource_Release
```

Use a fresh output directory for each build. The result contains a runtime ZIP,
individual module/plugin ZIPs, app ZIPs, a staging tree, and Packages.json.
The runtime ZIP includes the Browser and Package Manager utilities and their
bootstrap components. Install additional components/apps through either utility
or `Appeal.exe --install package.zip`. Nothing is published automatically.

`Windows/Build-Portable.ps1` invokes this builder. `Windows/Appeal.iss` consumes
its completed `Dist/Project_Resource_Release/Staging/Appeal` tree, so an Inno
installer includes the same native dependencies as the tested ZIP. Inno Setup
compilation/signing are separate release steps and were not performed here.

The previous per-repository packaging recipes are legacy entry points. Use the
built component ZIPs with the common installer for the new top-level Modules,
Plugins and Extensions layout. User app projects install separately into the
app library; they are not copied into the engine's Resources folder.

Linux Makefile/tar/deb paths have been updated for the engine/app split, but this
Windows validation does not certify Linux/Flatpak packaging. See
[resource layout](../Docs/Resource_Layout.md) for storage, manifests, examples and
known release boundaries. The separate source archive script remains available;
review its contents before publishing a multi-repository source bundle.

The Windows installer offers an enabled-by-default, first-install checkbox to
associate `.apkg` with Appeal. The open command quotes both the executable and
package path. Uninstall removes Appeal's handler registration, and setup notifies
Windows that associations changed. Windows can still require a user choice if a
different default app was previously selected. This does not package development
projects; Kingdoms Unknown stays unpacked while it is being developed.
