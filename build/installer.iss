; Turjuman installer (Inno Setup 6). build.ps1 fills in the {{...}} values.
#define AppVer "{{VERSION}}"

[Setup]
AppId={{8F3C2A51-7B7E-4C1E-9D2A-5E7A1B3C9D10}
AppName=ترجمان - Turjuman
AppVersion={#AppVer}
AppVerName=ترجمان - Turjuman {#AppVer}
AppPublisher=abuuoof
AppPublisherURL=https://github.com/abuuoof/turjuman
AppSupportURL=https://github.com/abuuoof/turjuman/issues
DefaultDirName={autopf}\Turjuman
DefaultGroupName=Turjuman
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir={{OUTDIR}}
OutputBaseFilename=Turjuman-Setup-{#AppVer}
SetupIconFile={{PROJ}}\assets\icon.ico
UninstallDisplayIcon={app}\Turjuman.exe
UninstallDisplayName=ترجمان - Turjuman
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes
LicenseFile={{PROJ}}\LICENSE.md

[Languages]
{{LANGS}}

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "portable"; Description: "نسخة محمولة: الإعدادات تنحفظ جنب البرنامج (للـWindows Sandbox) / Portable mode"; Flags: unchecked

[Files]
Source: "{{DIST}}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "{{PROJ}}\build\portable"; DestDir: "{app}"; Tasks: portable

[Icons]
Name: "{autoprograms}\ترجمان - Turjuman"; Filename: "{app}\Turjuman.exe"
Name: "{autodesktop}\ترجمان - Turjuman"; Filename: "{app}\Turjuman.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Turjuman.exe"; Description: "{cm:LaunchProgram,Turjuman}"; Flags: nowait postinstall skipifsilent
; after an in-app update (silent install) Turjuman reopens by itself
Filename: "{app}\Turjuman.exe"; Flags: nowait runasoriginaluser; Check: WizardSilent
