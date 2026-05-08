; Script Inno Setup para YouTube Downloader
; Gerado para o projeto YouTube Downloader v2.0

#define MyAppName "YouTube Downloader"
#define MyAppVersion "2.0"
#define MyAppPublisher "Hever"
#define MyAppURL "https://github.com/hever/youtube-downloader"
#define MyAppExeName "YouTubeDownloader.exe"
#define MyAppIcon "icon.ico"

[Setup]
; Informações básicas do aplicativo
AppId={{8A7C8E12-4F5D-4B3A-9A1D-8E5F2C3B6A7D}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

; Diretórios de instalação
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName} - Remover

; Configurações do instalador
OutputDir=installer
OutputBaseFilename=YouTubeDownloader_Setup
; SetupIconFile={#MyAppIcon}  ; COMENTADO - ícone temporariamente desabilitado
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin

; Arquitetura (64 bits)
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Ícones adicionais:"; Flags: unchecked

[Files]
; Arquivo principal do programa
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; Ícone do programa (comentado até ter um ícone válido)
; Source: "{#MyAppIcon}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Atalho no menu iniciar
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"

; Atalho na área de trabalho (opcional)
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

; Atalho de desinstalação
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
; Opção para executar após a instalação
Filename: "{app}\{#MyAppExeName}"; Description: "Executar {#MyAppName} agora"; Flags: postinstall nowait skipifsilent

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  ResultCode: Integer;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    if MsgBox('Deseja remover também as configurações e downloads salvos?', mbConfirmation, MB_YESNO) = IDYES then
    begin
      Exec('cmd.exe', '/c rmdir /s /q "' + ExpandConstant('{userdocs}\YouTube_Videos') + '"', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
      Exec('cmd.exe', '/c rmdir /s /q "' + ExpandConstant('{userdocs}\YouTube_Audios') + '"', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
    end;
  end;
end;

function InitializeSetup(): Boolean;
begin
  Result := True;
  MsgBox('Bem-vindo ao instalador do YouTube Downloader!' + #13#10 + #13#10 +
         'Este programa irá instalar o YouTube Downloader no seu computador.' + #13#10 +
         'Você poderá baixar vídeos e áudios do YouTube com qualidade selecionável.', 
         mbInformation, MB_OK);
end;