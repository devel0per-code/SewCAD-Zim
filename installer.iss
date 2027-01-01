[Setup]
AppName=SewCAD-Zim
AppVersion=1.0
DefaultDirName={autopf}\SewCAD-Zim
DefaultGroupName=SewCAD-Zim
OutputDir=installer
OutputBaseFilename=SewCAD-Setup
Compression=lzma2
SolidCompression=yes

[Files]
Source: "dist\SewCAD\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\SewCAD-Zim"; Filename: "{app}\SewCAD.exe"
Name: "{autodesktop}\SewCAD-Zim"; Filename: "{app}\SewCAD.exe"
SetupIconFile=sewcad.ico