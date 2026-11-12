; Inno Setup Script - Khaled AI Creative Studio
; يتطلب Inno Setup 6: https://jrsoftware.org/isinfo.php
#define AppName "Khaled AI Creative Studio"
#define AppVersion "1.0.0"
#define AppPublisher "Khaled Salman"
#define AppExeName "KhaledAI.exe"

[Setup]
AppId={{8F2C1A90-3B4D-4E5F-9A6B-KHALED2026}}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={autopf}\KhaledAI_CreativeStudio
DefaultGroupName=Khaled AI Creative Studio
OutputDir=installer
OutputBaseFilename=Khaled_AI_Creative_Studio_Setup
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "إنشاء أيقونة على سطح المكتب"; GroupDescription: "أيقونات إضافية"

[Files]
Source: "..\dist\KhaledAI\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Khaled AI Creative Studio"; Filename: "{app}\{#AppExeName}"
Name: "{autodesktop}\Khaled AI Creative Studio"; Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "تشغيل التطبيق الآن"; Flags: nowait postinstall skipifsilent
