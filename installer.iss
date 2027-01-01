#define AppName "FuryTS61 UNO"
#define AppVersion "4.7"
#define AppPublisher "FuryTS61 UNO"

[Setup]
AppId={{C064511B-4180-4607-B6D4-8A759CA78E81}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={localappdata}\Programs\FuryTS61-UNO
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64
LicenseFile=LICENSE
OutputDir=dist\installer
OutputBaseFilename=FuryTS61-UNO-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName={#AppName}
UninstallDisplayIcon={app}\FuryTS61-UNO.exe

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "dist\FuryTS61-UNO\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\FuryTS61-UNO.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\FuryTS61-UNO.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\FuryTS61-UNO.exe"; Description: "Launch {#AppName}"; Flags: postinstall nowait skipifsilent
