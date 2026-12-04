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
; Çalışan köprüyü kurulum kendisi kapatır ([Code] CloseBridge): Kur'a basılınca önce kapanma isteği
; gönderilir (1.6.2 ve sonrası ayarlarını kaydedip kapanır), kapanmayan eski sürüm sonlandırılır.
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
turkish.BridgeRunning=TranslateForever kapatılamadı. Lütfen köprünün penceresine sağ tıklayıp Tamamen kapat'ı seçin, sonra yeniden deneyin.
english.BridgeRunning=TranslateForever could not be closed. Right-click the bridge window, choose Quit completely and try again.
turkish.StartupGroup=Başlangıç:
turkish.StartupTask=Windows açılınca arka planda başlat (oyun açılınca görünür, Ctrl+Shift+Space her yerde çevirir)
english.StartupGroup=Startup:
english.StartupTask=Start in the background with Windows (shows up with the game, Ctrl+Shift+Space translates anywhere)
english.DeleteSettings=Delete the settings as well?%n%nYour languages, translation service and API key are in this folder:%n%1%n%nChoose No if you are going to install again.

[Tasks]
Name: "startup"; Description: "{cm:StartupTask}"; GroupDescription: "{cm:StartupGroup}"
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
; "Windows açılınca başlat": seçilirse köprünün menüsündeki seçenekle aynı kaydı yazar (main.pyw startup_command).
; --with-game ile başlayan köprü gizli bekler, oyun açılınca görünür, kapanınca yine gizlenir. Seçilmezse
; kurulum bir şey yazmaz (köprünün menüsünden açılmış kayıt kalır); kaldırma her iki durumda da siler.
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "{#AppName}"; ValueData: """{app}\{#AppExe}"" --with-game"; Tasks: startup; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: none; ValueName: "{#AppName}"; Flags: uninsdeletevalue

[Run]
; İlk kurulumda pencere görünür açılır (tanıtım notları). Güncellemede, Windows açılışında başlatma seçiliyse
; köprü gizli başlar: oyun açıksa hemen, değilse oyun açılınca görünür.
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent; Check: not StartHidden
Filename: "{app}\{#AppExe}"; Parameters: "--with-game"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent; Check: StartHidden

[Code]
const
  BridgeMutex = 'TranslateForeverBridgeSingleInstance';
  QuitEvent = 'TranslateForeverBridgeQuit';
  EVENT_MODIFY_STATE = $0002;

var
  WasInstalled: Boolean;                         { kurulumdan önce aynı klasörde program vardı (güncelleme) }

function StartHidden(): Boolean;
begin
  Result := WasInstalled and WizardIsTaskSelected('startup');
end;

function OpenEvent(dwDesiredAccess: DWORD; bInheritHandle: BOOL; lpName: String): THandle;
  external 'OpenEventW@kernel32.dll stdcall';
function SetEvent(hEvent: THandle): BOOL;
  external 'SetEvent@kernel32.dll stdcall';
function CloseHandle(hObject: THandle): BOOL;
  external 'CloseHandle@kernel32.dll stdcall';

{ Köprü kapandı mı: tek kopya kilidi (mutex) kalktı mı, en çok Ms milisaniye bekler. }
function WaitForBridgeExit(Ms: Integer): Boolean;
var
  I: Integer;
begin
  for I := 1 to Ms div 100 do
  begin
    if not CheckForMutexes(BridgeMutex) then
    begin
      Result := True;
      Exit;
    end;
    Sleep(100);
  end;
  Result := not CheckForMutexes(BridgeMutex);
end;

{ Çalışan köprüyü kapatır. Yeni sürümler kapanma olayını dinler, ayarlarını kaydedip kapanır;
  olayı tanımayan eski sürümler (1.6.1 ve öncesi, zip kopyaları) taskkill ile sonlandırılır. }
function CloseBridge(): Boolean;
var
  Handle: THandle;
  Code: Integer;
begin
  Result := True;
  if not CheckForMutexes(BridgeMutex) then
    Exit;
  Handle := OpenEvent(EVENT_MODIFY_STATE, False, QuitEvent);
  if Handle <> 0 then
  begin
    SetEvent(Handle);
    CloseHandle(Handle);
    if WaitForBridgeExit(5000) then
      Exit;
  end;
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM TranslateForever.exe', '', SW_HIDE, ewWaitUntilTerminated, Code);
  Result := WaitForBridgeExit(3000);
end;

{ Kur'a basılınca: köprü açıksa kapatılır. Kapanmazsa kurulum durur ve ne yapılacağını söyler. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  WasInstalled := FileExists(ExpandConstant('{app}\{#AppExe}'));
  if not CloseBridge() then
    Result := CustomMessage('BridgeRunning');
end;

{ Kaldırma başlarken: köprü açıksa kapatılır; kapanmazsa yeniden denemek ya da vazgeçmek sorulur. }
function InitializeUninstall(): Boolean;
begin
  Result := True;
  while not CloseBridge() do
    if MsgBox(CustomMessage('BridgeRunning'), mbError, MB_RETRYCANCEL) = IDCANCEL then
    begin
      Result := False;
      Exit;
    end;
end;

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
