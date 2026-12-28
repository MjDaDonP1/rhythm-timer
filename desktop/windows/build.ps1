# Rhythm Timer -> RhythmTimer-Windows.exe. Braucht nur Windows, kein Visual Studio und kein .NET SDK.
# Copyright (C) 2026 Marvin Jaenich (ColdFro Games) - SPDX-License-Identifier: GPL-3.0-or-later
# Aufruf:  powershell -ExecutionPolicy Bypass -File desktop\windows\build.ps1     -> out\RhythmTimer-Windows.exe
# (Diese Datei bleibt ohne Umlaute, weil Windows PowerShell sie sonst falsch liest.)
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = 'Tls12'
$here = $PSScriptRoot; $root = (Resolve-Path "$here\..\..").Path; $web = "$root\assets"; $tmp = "$root\build\windows"; $out = "$root\out"
New-Item -ItemType Directory -Force $tmp, $out | Out-Null

# WebView2-Bibliotheken von Microsoft, feste Version mit Pruefsumme
$sdk = '1.0.3650.58'; $sum = '911A472128C82AC8BAA0C486C23342CC9DD6E7DC50D754E676726642CA065C60'
$zip = "$tmp\webview2-$sdk.zip"; $lib = "$tmp\webview2-$sdk"
if (-not (Test-Path $zip)) { Invoke-WebRequest "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/$sdk/microsoft.web.webview2.$sdk.nupkg" -OutFile $zip -UseBasicParsing }
if ((Get-FileHash $zip).Hash -ne $sum) { throw "Pruefsumme von $zip stimmt nicht" }
if (-not (Test-Path $lib)) { Expand-Archive $zip $lib }
$core = "$lib\lib\net462\Microsoft.Web.WebView2.Core.dll"; $forms = "$lib\lib\net462\Microsoft.Web.WebView2.WinForms.dll"

# Die Versionsnummer steht nur in index.html
$html = [IO.File]::ReadAllText("$web\index.html")
if ($html -notmatch 'name="version" content="([\d.]+)"') { throw 'Keine Version in index.html' }
$version = $Matches[1]
[IO.File]::WriteAllText("$tmp\Version.cs", "using System.Reflection; [assembly: AssemblyVersion(`"$version.0`")] [assembly: AssemblyFileVersion(`"$version.0`")] [assembly: AssemblyInformationalVersion(`"$version`")]")

$args2 = @('/nologo', '/nowarn:0649', '/target:winexe', '/platform:x64', '/optimize+', '/codepage:65001', "/out:$out\RhythmTimer-Windows.exe",
    "/win32icon:$here\icon.ico", "/win32manifest:$here\app.manifest", "/reference:$core", "/reference:$forms",
    '/reference:System.dll', '/reference:System.Core.dll', '/reference:System.Drawing.dll', '/reference:System.Windows.Forms.dll',
    "/resource:$core,Microsoft.Web.WebView2.Core.dll", "/resource:$forms,Microsoft.Web.WebView2.WinForms.dll",
    "/resource:$lib\runtimes\win-x64\native\WebView2Loader.dll,WebView2Loader.dll", "/resource:$lib\LICENSE.txt,LICENSE.WebView2.txt",
    "/resource:$here\icon.ico,icon.ico", "/resource:$root\LICENSE,LICENSE.txt", "/resource:$root\NOTICE.md,NOTICE.md")
foreach ($f in 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png') { $args2 += "/resource:$web\$($f.Replace('/', '\')),web/$f" }
& "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" $args2 "$here\RhythmTimer.cs" "$tmp\Version.cs"
if ($LASTEXITCODE) { throw 'Kompilieren fehlgeschlagen' }
Get-Item "$out\RhythmTimer-Windows.exe" | Select-Object Name, Length
