#define MyAppName "Appeal"
#define MyAppVersion "1.0.0-beta.1"
#define MyAppPublisher "Red Whistle"
#define MyAppExeName "Appeal.exe"

[Setup]
AppId={{A63D1B7D-4251-45A4-9151-6E6B6553B4E8}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
ChangesAssociations=yes
OutputDir=..\..\Dist
OutputBaseFilename=Appeal-{#MyAppVersion}-windows-x64-installer
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\..\Resources\Examples\Getting_Started\Graphics\Icons\red_whistle_icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}

[Tasks]
Name: "associateapkg"; Description: "Associate .apkg app packages with Appeal"; GroupDescription: "File associations:"; Flags: checkedonce

[Registry]
Root: HKA; Subkey: "Software\Classes\.apkg"; ValueType: string; ValueName: ""; ValueData: "Appeal.AppPackage"; Flags: uninsdeletevalue; Tasks: associateapkg
Root: HKA; Subkey: "Software\Classes\.apkg\OpenWithProgids"; ValueType: string; ValueName: "Appeal.AppPackage"; ValueData: ""; Flags: uninsdeletevalue; Tasks: associateapkg
Root: HKA; Subkey: "Software\Classes\Appeal.AppPackage"; ValueType: string; ValueName: ""; ValueData: "Appeal App Package"; Flags: uninsdeletekey; Tasks: associateapkg
Root: HKA; Subkey: "Software\Classes\Appeal.AppPackage\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\{#MyAppExeName},0"; Tasks: associateapkg
Root: HKA; Subkey: "Software\Classes\Appeal.AppPackage\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\{#MyAppExeName}"" ""%1"""; Tasks: associateapkg

[Files]
Source: "..\..\Dist\Project_Resource_Release\Staging\Appeal\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Appeal"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Appeal"; Flags: nowait postinstall skipifsilent; WorkingDir: "{app}"
