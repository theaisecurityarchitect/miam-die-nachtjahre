; Windows-Installer (Inno Setup 6). Installiert ohne Administratorrechte für den angemeldeten Nutzer.
#ifndef Fassung
  #define Fassung "0.1.0"
#endif
[Setup]
AppId={{7B0B6C7E-5B0F-4E57-9C41-1D3C7A6E0A11}
AppName=Miam – Die Nachtjahre
AppVersion={#Fassung}
AppPublisher=Stefanski Production
DefaultDirName={autopf}\Miam Die Nachtjahre
DefaultGroupName=Miam – Die Nachtjahre
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\ausgabe
OutputBaseFilename=Nachtjahre-Windows-Setup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\Nachtjahre.exe
[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"
[Tasks]
Name: "desktop"; Description: "{cm:CreateDesktopIcon}"
[Files]
Source: "..\spiel\Nachtjahre\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\Miam – Die Nachtjahre"; Filename: "{app}\Nachtjahre.exe"
Name: "{autodesktop}\Miam – Die Nachtjahre"; Filename: "{app}\Nachtjahre.exe"; Tasks: desktop
[Run]
Filename: "{app}\Nachtjahre.exe"; Description: "{cm:LaunchProgram,Miam – Die Nachtjahre}"; Flags: nowait postinstall skipifsilent
