# Windows PowerShell 5.1+. Default is read-only. Never recurse through a junction.
[CmdletBinding()]
param([string]$SkillsDir = (Join-Path $env:USERPROFILE '.cline\skills'),
      [switch]$Apply, [switch]$Migrate)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$manifest = Get-Content -Raw -LiteralPath "$root\manifest.json" | ConvertFrom-Json
$names = @('gh-induction','gh-work','gh-clean')
if ($manifest.id -ne 'ipd' -or ($manifest.globalSkillLinks -join ',') -ne ($names -join ',')) {throw 'Unexpected skill manifest'}
if (![IO.Path]::IsPathRooted($SkillsDir)) {throw 'Expected an absolute Cline skills path'}
$globalDir = [IO.Path]::GetFullPath($SkillsDir).TrimEnd('\')
$workspace = "$root\local\vscode-profile\workspace\.cline\skills"
if ($globalDir -eq $workspace -or $globalDir -eq "$root\skills") {throw 'Invalid global skills directory'}
function Entry($dir,$name) {
    if (Test-Path -LiteralPath $dir -PathType Container) {
        Get-ChildItem -LiteralPath $dir -Force | Where-Object Name -eq $name
    }
}
function Linked($item,$target) {
    if (!$item -or $item.LinkType -ne 'Junction' -or @($item.Target)[0] -ne $target) {return $false}
    $file = Join-Path $item.FullName 'SKILL.md'
    return ((Test-Path -LiteralPath $file -PathType Leaf) -and
        (Get-FileHash -LiteralPath $file).Hash -eq (Get-FileHash -LiteralPath "$target\SKILL.md").Hash)
}
$moves = @(); $links = @()
foreach ($name in $names) {
    $target = "$root\skills\$name"
    $source = Get-Content -LiteralPath "$target\SKILL.md" -Raw -Encoding UTF8
    if ($source -notmatch "(?m)^name: $name\s*$" -or $source.Contains('GH_CLINE')) {throw "Invalid source: $name"}
    foreach ($dir in @($globalDir,$workspace)) {
        $item = Entry $dir $name
        if ($dir -eq $globalDir) {
            if (Linked $item $target) {Write-Output "OK $name"; continue}
            $links += $name
        }
        if (!$item) {continue}
        if (!$item.PSIsContainer -or ($item.LinkType -and $item.LinkType -ne 'Junction')) {throw "Unexpected entry: $($item.FullName)"}
        $scope = if ($dir -eq $globalDir) {'global'} else {'workspace'}
        $moves += [pscustomobject]@{path=$item.FullName;archive="$scope-$name";target=$item.Target}
    }
}
if (!$moves.Count -and !$links.Count) {return}
$moves | ForEach-Object {Write-Output "Archive: $($_.path)"}
$links | ForEach-Object {Write-Output "Link: $globalDir\$_ -> $root\skills\$_"}
if (!$Apply) {throw 'Changes required; no changes made'}
if ($moves.Count -and !$Migrate) {throw 'Review conflicts before using -Migrate'}
$backup = "$root\local\system-backups\skills-$([guid]::NewGuid().ToString('N'))"
$saved = @(); $created = @()
try {
    if ($moves.Count) {
        [IO.Directory]::CreateDirectory($backup) | Out-Null
        Write-Output "Backup: $backup"
        $moves | ConvertTo-Json | Set-Content -LiteralPath "$backup\mapping.json" -Encoding UTF8
        foreach ($m in $moves) {
            $dest = "$backup\$($m.archive)"
            # Directory.Move fails safely across volumes; do not copy a link target.
            [IO.Directory]::Move($m.path,$dest)
            $saved += $m
        }
    }
    [IO.Directory]::CreateDirectory($globalDir) | Out-Null
    foreach ($name in $links) {
        New-Item -ItemType Junction -Path "$globalDir\$name" -Target "$root\skills\$name" -ErrorAction Stop | Out-Null
        $created += $name
    }
    foreach ($name in $names) {
        if (!(Linked (Entry $globalDir $name) "$root\skills\$name") -or (Entry $workspace $name)) {throw "Verification failed: $name"}
        Write-Output "Verified $name"
    }
} catch {
    foreach ($name in $created) {
        $item = Entry $globalDir $name
        if ($item.LinkType -eq 'Junction' -and @($item.Target)[0] -eq "$root\skills\$name") {
            [IO.Directory]::Delete($item.FullName, $false)
        }
    }
    foreach ($m in $saved) {[IO.Directory]::Move("$backup\$($m.archive)",$m.path)}
    throw
}