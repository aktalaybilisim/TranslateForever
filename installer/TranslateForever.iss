; TranslateForever masaüstü köprüsünün kurulum programı (Inno Setup 6).
; tools/build_installer.py derler: önce tools/build_bridge.py ile dist/TranslateForever klasörü oluşmalı.
;   ISCC /DAppVersion=1.6.1 installer\TranslateForever.iss
; Kurulum yeri: "Tüm kullanıcılar" seçilirse Program Files (yönetici izni ister), "Yalnızca benim için"
; seçilirse kullanıcının AppData\Local\Programs klasörü. Ayarlar her iki durumda da %APPDATA%\TranslateForever
; klasöründedir (main.pyw kurulu kopyayı unins000.exe'den tanır). Kaldırırken ayarların silinmesi sorulur.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "TranslateForever"
#define AppExe "TranslateForever.exe"
#define Root ".."

[Setup]
AppId={{5B0F3C1E-7A3D-4E8B-9C61-2F4D8A6B1E07}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=PlusWorks Studio
AppPublisherURL=https://github.com/aktalaybilisim/TranslateForever
AppSupportURL=https://github.com/aktalaybilisim/TranslateForever/issues
AppUpdatesURL=https://github.com/aktalaybilisim/TranslateForever/releases
VersionInfoVersion={#AppVersion}
VersionInfoCompany=PlusWorks Studio
VersionInfoDescription=TranslateForever desktop bridge setup
VersionInfoProductName={#AppName}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=dialog
UsedUserAreasWarning=no
; Çalışan köprü dosyaları kilitler: kurulum ve kaldırma önce kapatılmasını ister.
AppMutex=TranslateForeverBridgeSingleInstance
CloseApplications=yes
RestartApplications=no
SetupIconFile={#Root}\build\TranslateForever.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
LicenseFile={#Root}\LICENSE
OutputDir={#Root}\dist
OutputBaseFilename=TranslateForever-setup-{#AppVersion}
; Hafif (zip) sıkıştırma, tek blok değil: en sıkı ayar (LZMA2, tek blok) yapay zekâ tabanlı bazı
; antivirüslerde "gizlenmiş kod" yanlış alarmı veriyordu (VirusTotal 4/69; zip ile 2/68).
Compression=zip
SolidCompression=no
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
turkish.DeleteSettings=Ayarlar da silinsin mi?%n%nDiller, çeviri servisi ve API anahtarınız şu klasörde duruyor:%n%1%n%nYeniden kuracaksanız Hayır'ı seçin.
english.DeleteSettings=Delete the settings as well?%n%nYour languages, translation service and API key are in this folder:%n%1%n%nChoose No if you are going to install again.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Zip'ten çıkarılan eski kopyanın kendi koyduğu kısayollar: kurulumunkiyle çift görünmesin.
Type: files; Name: "{userdesktop}\{#AppName}.lnk"
Type: files; Name: "{userprograms}\{#AppName}.lnk"

[Files]
Source: "{#Root}\dist\TranslateForever\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Root}\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Registry]
; "Windows açılınca başlat" seçeneğinin kaydı: kurulum bir şey yazmaz, kaldırma siler.
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "{#AppName}"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Data: String;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  Data := ExpandConstant('{userappdata}\{#AppName}');
  if not DirExists(Data) then
    Exit;
  if UninstallSilent then
    Exit;
  if MsgBox(FmtMessage(CustomMessage('DeleteSettings'), [Data]), mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    DelTree(Data, True, True, True);
end;
