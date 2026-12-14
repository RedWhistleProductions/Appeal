# Linux Mint 21.x testing

Use the amd64 Debian installer from the 1.0.0-beta.2 GitHub release. Mint 21.x uses the Ubuntu 22.04 package base; this release is compiled against that base.

From the directory containing the download:

```sh
sudo apt install ./appeal_1.0.0~beta2_amd64.deb
appeal --help
appeal
```

The package includes all 14 modules and 18 Linux plugins, including Network and the GTK App Browser. It adds an Appeal application-menu entry. The engine is installed in `/opt/appeal`; app projects and user saves belong in your user folders. Component installation into `/opt/appeal` requires write permission; the included standard components are already installed.

The portable tar.gz provides the same runtime. Extract it, install the packages listed in Linux-Dependencies.txt using your package manager, and run `./Appeal` from the extracted folder. The .deb is the recommended route because apt resolves the dependencies.

Check that Browser opens, the graphics are visible, keyboard/mouse interaction works, and the window closes normally. The App Browser is also available with:

```sh
appeal /opt/appeal/Apps/Utility/App_Browser
```

Keep any error text from the terminal. The automated release checks use Ubuntu 22.04 containers and software-rendered graphics; the Mint desktop, its GPU driver, physical controller, and two-computer network operation still need hands-on testing.

After both computers pass the basic launch check, extract Appeal-Network-Test-Kit.zip and follow its README. It provides a TCP echo server/client pair so each computer can be tested in both roles without editing source code.
