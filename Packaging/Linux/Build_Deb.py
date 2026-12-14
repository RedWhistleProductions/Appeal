"""Create a Debian installer from the tested Linux runtime staging tree."""
import pathlib,sys,json,shutil,subprocess,tempfile,os
root=pathlib.Path(__file__).resolve().parents[2];release=pathlib.Path(sys.argv[1]).resolve();runtime=release/'Staging/Appeal'
version=(root/'VERSION').read_text().strip().replace('-beta.','~beta')
with tempfile.TemporaryDirectory(prefix='appeal-deb-') as temporary:
 stage=pathlib.Path(temporary);engine=stage/'opt/appeal';shutil.copytree(runtime,engine)
 binary=[runtime/'Appeal',*runtime.glob('Modules/*/*.so'),*runtime.glob('Plugins/*/*/*.so')]
 work=stage/'shlibs';(work/'debian').mkdir(parents=True)
 (work/'debian/control').write_text('Source: appeal\nSection: games\nPriority: optional\nMaintainer: Red Whistle\n\nPackage: appeal\nArchitecture: amd64\nDescription: Appeal runtime\n')
 result=subprocess.run(['dpkg-shlibdeps','--ignore-missing-info','-O',*['-e'+str(p) for p in binary]],cwd=work,capture_output=True,text=True,check=True)
 deps=next(line.split('=',1)[1] for line in result.stdout.splitlines() if line.startswith('shlibs:Depends='))
 shutil.rmtree(work)
 (stage/'DEBIAN').mkdir();(stage/'DEBIAN/control').write_text(f'Package: appeal\nVersion: {version}\nSection: games\nPriority: optional\nArchitecture: amd64\nMaintainer: Red Whistle\nDepends: {deps}, libarchive-tools\nDescription: Appeal runtime and native modules/plugins\n Includes graphics, audio, network, editors and native App Browser.\n')
 bindir=stage/'usr/bin';bindir.mkdir(parents=True);launcher=bindir/'appeal';launcher.write_text('#!/bin/sh\nexec /opt/appeal/Appeal "$@"\n');launcher.chmod(0o755)
 desktop=stage/'usr/share/applications';desktop.mkdir(parents=True);shutil.copy2(root/'Packaging/Linux/org.redwhistle.appeal.desktop',desktop)
 icon=stage/'usr/share/icons/hicolor/256x256/apps';icon.mkdir(parents=True);shutil.copy2(root/'Resources/Examples/Getting_Started/Graphics/Icons/red_whistle_icon.png',icon/'org.redwhistle.appeal.png')
 for p in stage.rglob('*'):
  if p.is_dir():p.chmod(0o755)
  else:p.chmod(0o755 if p==launcher or p==engine/'Appeal' else 0o644)
 filename_version=version.replace('~','.')
 destination=release/f'appeal_{filename_version}_amd64.deb'
 subprocess.run(['dpkg-deb','-Zgzip','--root-owner-group','--build',str(stage),str(destination)],check=True)
 (release/'Linux-Dependencies.txt').write_text(deps+', libarchive-tools\n')
 print(destination)

