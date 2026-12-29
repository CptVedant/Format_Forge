param([Parameter(Mandatory)][ValidateSet('Install','Uninstall')] [string]$Action)
$ErrorActionPreference = 'Stop'
$version = '9.0.2'
$archive = "ffmpeg-$version-essentials_build"
$url = "https://www.gyan.dev/ffmpeg/builds/packages/$archive.zip"
$checksum = '60f467265b1e312373dbcd92200c2618a74850f98d3d078e94296bb3fa2047ba'
$root = Join-Path $env:LOCALAPPDATA 'FormatForge'
$record = Join-Path $root 'install-record.json'
$folder = Join-Path $root "ffmpeg\$version"
$bin = Join-Path $folder 'bin'

function WorkingPair($directory) {
    foreach ($name in 'ffmpeg.exe','ffprobe.exe') {
        if ($directory) {
            $tool = Join-Path $directory $name
            if (!(Test-Path -LiteralPath $tool -PathType Leaf)) { return $false }
        } else {
            $command = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue
            if (!$command) { return $false }
            $tool = $command.Source
        }
        & $tool -version *> $null
        if ($LASTEXITCODE -ne 0) { return $false }
    }
    return $true
}

function Download($destination) {
    if (!$url.StartsWith('https://www.gyan.dev/ffmpeg/builds/packages/')) {
        throw 'Invalid FFmpeg download source.'
    }
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Write-Host "Downloading $archive.zip from www.gyan.dev..."
    $ProgressPreference = 'Continue'
    Invoke-WebRequest -UseBasicParsing -Uri $url -MaximumRedirection 0 -TimeoutSec 300 -OutFile $destination
}

function ReadPath {
    return [Environment]::GetEnvironmentVariable('Path','User')
}

function WritePath($value) {
    [Environment]::SetEnvironmentVariable('Path',$value,'User')
}

function InstallTools {
    Write-Host 'Checking for existing FFmpeg and FFprobe tools...'
    if ((WorkingPair '') -or ((Test-Path -LiteralPath $record) -and (WorkingPair $bin))) {
        Write-Host 'FFmpeg and FFprobe already work. Skipping installation.'
        return
    }
    if ((Test-Path -LiteralPath $record) -or (Test-Path -LiteralPath $folder)) {
        throw "Existing installation found. Review $root before reinstalling."
    }
    $stage = Join-Path $root ([guid]::NewGuid().ToString())
    $zip = Join-Path $stage 'download.zip'
    New-Item -Path $stage -ItemType Directory -Force | Out-Null
    try {
        Download $zip
        Write-Host 'Verifying download checksum...'
        if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $checksum) {
            throw 'FFmpeg checksum mismatch. Download discarded before extraction.'
        }
        Write-Host 'Extracting FFmpeg...'
        Expand-Archive -LiteralPath $zip -DestinationPath $stage
        Write-Host 'Testing FFmpeg and FFprobe...'
        $source = Join-Path $stage $archive
        if (!(WorkingPair (Join-Path $source 'bin'))) { throw 'Downloaded tools failed validation.' }
        Write-Host 'Installing tools and checking the user PATH...'
        $previous = ReadPath
        $added = ($previous -split ';') -notcontains $bin
        $info = [ordered]@{folder=$folder; pathEntry=$bin; added=$added; version=$version; checksum=$checksum}
        New-Item -ItemType Directory -Force -Path (Split-Path $folder) | Out-Null
        [IO.Directory]::Move($source,$folder)
        try {
            $info | ConvertTo-Json | Out-File -LiteralPath $record -Encoding utf8 -NoClobber
            if ($added) {
                if ($previous) { WritePath "$previous;$bin" } else { WritePath $bin }
            }
        } catch {
            if (Test-Path -LiteralPath $record) {
                $saved = Get-Content -Raw -LiteralPath $record
                if ($saved.Trim() -eq ($info | ConvertTo-Json).Trim()) {
                    Remove-Item -LiteralPath $record
                }
            }
            [IO.Directory]::Move($folder,$source)
            throw
        }
        Write-Host "Installed FFmpeg $version. Reopen FormatForge and any terminals."
    } finally {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
}

function UninstallTools {
    if (!(Test-Path -LiteralPath $record)) {
        Write-Host 'No FormatForge installation record. Nothing to remove.'
        return
    }
    $info = Get-Content -Raw -LiteralPath $record | ConvertFrom-Json
    if ($info.folder -ne $folder -or $info.pathEntry -ne $bin -or
        $info.version -ne $version -or $info.checksum -ne $checksum -or
        $info.added -isnot [bool]) { throw 'Invalid installation record. No changes made.' }
    $remove = (Read-Host "Delete the recorded FFmpeg folder $folder including its contents? [y/N]") -eq 'y'
    if ($info.added) {
        $entries = [Collections.Generic.List[string]]::new()
        $entries.AddRange([string[]]((ReadPath) -split ';'))
        $index = $entries.LastIndexOf($bin)
        if ($index -ge 0) {
            $entries.RemoveAt($index)
            WritePath ($entries -join ';')
        }
    }
    if ($remove -and (Test-Path -LiteralPath $folder)) {
        foreach ($path in $root,(Split-Path $folder),$folder) {
            if ((Get-Item -LiteralPath $path).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw 'Refusing to delete a linked folder.'
            }
        }
        Remove-Item -LiteralPath $folder -Recurse -Force
    }
    Remove-Item -LiteralPath $record
    Write-Host 'Setup record removed. Other PATH entries preserved.'
}

try {
    if ($Action -eq 'Install') { InstallTools } else { UninstallTools }
} catch {
    Write-Host "Setup failed: $_"
    exit 1
}
