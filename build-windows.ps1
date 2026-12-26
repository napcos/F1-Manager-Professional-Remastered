#requires -Version 5.1
[CmdletBinding()]
param(
    [string]$Iso = (Join-Path $PSScriptRoot 'F1_PRO.iso'),
    [string]$SevenZip = "$env:ProgramFiles\7-Zip\7z.exe"
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne 'Win32NT' -or ![Environment]::Is64BitOperatingSystem) {
    throw 'Serve Windows x64.'
}
$disc = (Get-Item -LiteralPath $Iso -ErrorAction Stop).FullName
if (!(Test-Path -LiteralPath $disc -PathType Leaf)) { throw 'Seleziona un file ISO.' }
if (!(Test-Path -LiteralPath $SevenZip -PathType Leaf)) {
    throw 'Installa 7-Zip x64 24.01 o successivo oppure indica -SevenZip con il percorso di 7z.exe.'
}
$SevenZip = (Get-Item -LiteralPath $SevenZip).FullName
$cache = Join-Path $PSScriptRoot 'build/windows-cache'
$dist = Join-Path $PSScriptRoot 'dist'
$stage = Join-Path $dist ('.windows-' + [guid]::NewGuid().ToString('N'))
$game = Join-Path $stage 'F1man'
$data = Join-Path $game 'data'
$target = Join-Path $dist 'windows'
$oldPath = $env:PATH
$oldTls = [Net.ServicePointManager]::SecurityProtocol
$oldProgress = $ProgressPreference

function Get-VerifiedArchive([string]$Url,[string]$Digest) {
    $file = Join-Path $cache ([IO.Path]::GetFileName($Url))
    $new = !(Test-Path -LiteralPath $file)
    $source = if ($new) { Join-Path $stage 'download' } else { $file }
    if ($new) {
        Write-Host "Download di $([IO.Path]::GetFileName($file))"
        Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile $source
    }
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $Digest) {
        throw "SHA-256 errato per $file. Controlla la cache prima di riprovare."
    }
    if ($new) { Move-Item -LiteralPath $source -Destination $file }
    return $file
}

function Expand-BuildPackage([string]$Archive,[string]$Destination,[string]$Format) {
    & $SevenZip x -y -bd -bb0 "-t$Format" "-o$Destination" $Archive | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Errore di estrazione di $Archive" }
}

function Invoke-Compiler([string[]]$Options) {
    & $compiler '-std=c++17' '-O2' '-static' '-s' @Options
    if ($LASTEXITCODE -ne 0) { throw "Compilazione fallita per $($Options -join ' ')" }
}

function Export-DiscData([string]$Tool,[string]$Option,[string]$Name) {
    # La redirezione testuale di Windows PowerShell 5.1 altera i dati binari.
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo.FileName = $Tool
    $process.StartInfo.Arguments = '"' + $disc + '" ' + $Option
    $process.StartInfo.UseShellExecute = $false
    $process.StartInfo.RedirectStandardOutput = $true
    $stream = [IO.File]::Create((Join-Path $data $Name))
    try {
        [void]$process.Start()
        $process.StandardOutput.BaseStream.CopyTo($stream)
        $process.WaitForExit()
        if ($process.ExitCode -ne 0 -or $stream.Length -eq 0) { throw "Importazione fallita per $Name" }
    } finally {
        $stream.Dispose()
        $process.Dispose()
    }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    $ProgressPreference = 'SilentlyContinue'
    [Net.ServicePointManager]::SecurityProtocol = $oldTls -bor [Net.SecurityProtocolType]::Tls12
    [void][IO.Directory]::CreateDirectory($cache)
    [void][IO.Directory]::CreateDirectory($data)
    $version = '16.2.0posix-23.1.3-14.0.0-ucrt-r3'
    $url = "https://github.com/brechtsanders/winlibs_mingw/releases/download/$version/winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.zip"
    $tools = Get-VerifiedArchive $url '3c69305081e4a647144339a936244fcf7d3d9e558319e1ad7be2cd2886d4b6a1'
    Expand-BuildPackage $tools $stage 'zip'
    $compiler = Join-Path $stage 'mingw64/bin/g++.exe'
    $env:PATH = (Split-Path -Parent $compiler) + ';' + $oldPath
    foreach ($line in Get-Content -LiteralPath 'windows-deps.txt') {
        $digest,$uri = $line -split ' ',2
        $archive = Get-VerifiedArchive $uri $digest
        if ($archive.EndsWith('.zst')) {
            Expand-BuildPackage $archive $stage 'zstd'
            $tar = Join-Path $stage ([IO.Path]::GetFileNameWithoutExtension($archive))
            Expand-BuildPackage $tar $stage 'tar'
        } else {
            Expand-BuildPackage $archive $game 'zip'
        }
    }

    Write-Host 'Importazione della ISO italiana'
    $reader = Join-Path $stage 'reader.exe'
    $gallery = Join-Path $stage 'gallery.exe'
    Invoke-Compiler @('main.cpp','-o',$reader)
    Invoke-Compiler @('gallery.cpp','-o',$gallery)
    Export-DiscData $reader '' 'index'
    foreach ($key in 'roster','offices','economy','finance','technical','laps','cargo','climate','calendar') {
        Export-DiscData $reader "--$key" $key
    }
    Export-DiscData $gallery '--pack' 'risorse03.bin'

    Write-Host 'Compilazione di F1man per Windows x64'
    $sdk = Join-Path $stage 'ucrt64'
    $launcher = Join-Path $game 'F1man.exe'
    Invoke-Compiler @('-municode','windows.cpp','-o',$launcher)
    Invoke-Compiler @('-DUSE_SDL2','-shared','-Wl,--export-all-symbols',
        'storage.cpp','costs.cpp','personnel.cpp','motore/ponte.cpp','input.cpp','core.cpp',
        "$sdk/lib/libSDL2.dll.a","$sdk/lib/libjson-c.dll.a",'-o',"$game/core.dll")
    Copy-Item -LiteralPath "$sdk/bin/SDL2.dll","$sdk/bin/libjson-c-5.dll" -Destination $game
    $fonts = Join-Path $sdk 'share/fonts/TTF'
    Copy-Item -LiteralPath "$fonts/DejaVuSans-Bold.ttf","$fonts/DejaVuSansCondensed-BoldOblique.ttf" -Destination $game
    Copy-Item -LiteralPath "$sdk/share/licenses",'ambienti','VERSION' -Recurse -Destination $game
    foreach ($module in Get-Content -LiteralPath 'game-modules.txt') {
        Copy-Item -LiteralPath "$module.py" -Destination $game
    }
    & $launcher --test
    if ($LASTEXITCODE -ne 0) { throw 'Test di avvio fallito. La build precedente viene conservata.' }
    [IO.File]::WriteAllText((Join-Path $game '.f1man-build'),'')
    $previous = Join-Path $dist 'windows.previous'
    $backedUp = $false
    if (Test-Path -LiteralPath $target) {
        if (!(Test-Path -LiteralPath "$target/.f1man-build") -or (Test-Path -LiteralPath $previous)) {
            throw 'Sposta la cartella dist/windows o dist/windows.previous prima di continuare.'
        }
        [IO.Directory]::Move($target,$previous)
        $backedUp = $true
    }
    try {
        [IO.Directory]::Move($game,$target)
    } catch {
        if ($backedUp) { [IO.Directory]::Move($previous,$target) }
        throw
    }
    if ($backedUp) { Remove-Item -LiteralPath $previous -Recurse -Force }
    Write-Host "Gioco pronto in $target\F1man.exe"
} finally {
    $env:PATH = $oldPath
    $ProgressPreference = $oldProgress
    [Net.ServicePointManager]::SecurityProtocol = $oldTls
    Pop-Location
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
