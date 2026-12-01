; Inno Setup 6 script for Orbitrack Desktop.
; Normally invoked by packaging/build.py, which passes AppVersion, OutputBase and OutputDir:
;   iscc /DAppVersion=1.0.0 /DOutputBase=Orbitrack-1.0.0-windows-x64-setup /DOutputDir=..\release packaging\installer.iss
; Expects the PyInstaller folder build in dist\Orbitrack.

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#ifndef OutputBase
  #define OutputBase "Orbitrack-" + AppVersion + "-windows-x64-setup"
#endif
#ifndef OutputDir
  #define OutputDir "..\release"
#endif

[Setup]
AppId={{6A6C81DD-A118-4588-B36F-B54D31002DDF}
AppName=Orbitrack
AppVersion={#AppVersion}
AppVerName=Orbitrack {#AppVersion}
AppPublisher=Pantheon Team
AppPublisherURL=https://github.com/RegulusAnon/orbitrack-desktop
AppSupportURL=https://github.com/RegulusAnon/orbitrack-desktop/issues
AppCopyright=MIT License - Powered by Pantheon Team @ 2026
DefaultDirName={autopf}\Orbitrack
DefaultGroupName=Orbitrack
DisableProgramGroupPage=yes
; Install for the current user without admin rights by default; allow all-users install.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#OutputDir}
OutputBaseFilename={#OutputBase}
SetupIconFile=assets\orbitrack.ico
UninstallDisplayIcon={app}\Orbitrack.exe
LicenseFile=..\LICENSE
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
MinVersion=10.0

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\Orbitrack\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Orbitrack"; Filename: "{app}\Orbitrack.exe"
Name: "{autodesktop}\Orbitrack"; Filename: "{app}\Orbitrack.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Orbitrack.exe"; Description: "{cm:LaunchProgram,Orbitrack}"; Flags: nowait postinstall skipifsilent

; User data (%LOCALAPPDATA%\Orbitrack: settings, cache, logs) is kept on uninstall.
