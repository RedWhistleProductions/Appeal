# Native GUI and App Browser

The Native_GUI module loads a platform plugin independently of Graphics. Windows uses Win32 common controls and XInput; Linux has a GTK 3 / SDL2 backend. The supported initial controls are a native window, application icon view, selection/events and information dialogs. Arbitrary forms and macOS are outside the current implementation.

Build and launch from the engine root:

```
make -f Makefile app-browser
```

Run the host regression with `make -f Makefile test-native-gui`. The test plugin lives under the module's Test directory; production plugins remain separate repositories under Plugins/Native_GUI.

App Browser was copied from Apps/Utility/Browser and remains a separate app. It scans Appeal_Home/Apps for App.json folders and presents app tiles directly, with no Games or Utility category tiles. Custom icons are Icon.ico on Windows and Icon.png on Linux; system icons are used otherwise. Keyboard arrows select, Enter and double-click launch, and controller D-pad/A/B select, launch and exit. Windows also supports the left stick. Launch uses Appeal's existing Launch_App command. Failures show a native dialog.

Windows verification completed: host/module/backend builds; native window with six application tiles and visible icons; keyboard selection highlight; Enter launched a temporary test app which wrote APP_BROWSER_LAUNCH_PASSED; window close exited; core preprocessor and named-list tests; real-host regression checking Apps root, Activate, Selected, Launch_App, Close. The temporary UI fixture was removed. Linux compilation/runtime and physical controller operation remain unverified. The automated regression uses the module Test backend and does not replace those checks.
