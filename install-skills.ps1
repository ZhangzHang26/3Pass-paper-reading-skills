param(
    [string]$TargetDir = "$HOME\.agents\skills",
    [switch]$Force
)

$ErrorActionPreference = "Stop"

$RepoSkills = Join-Path $PSScriptRoot "skills"
if (-not (Test-Path $RepoSkills)) {
    Write-Error "Skills directory not found at $RepoSkills"
    exit 1
}

if (-not (Test-Path $TargetDir)) {
    New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
}

$Items = Get-ChildItem -Path $RepoSkills -Directory
foreach ($Item in $Items) {
    $Dst = Join-Path $TargetDir $Item.Name
    if (Test-Path $Dst) {
        if (-not $Force) {
            $Answer = Read-Host "Skill '$($Item.Name)' already exists at $Dst. Overwrite? (y/N)"
            if ($Answer -notmatch "^[Yy]$") {
                Write-Host "Skipped: $($Item.Name)"
                continue
            }
        }
        Remove-Item -Path $Dst -Recurse -Force
    }
    Copy-Item -Path $Item.FullName -Destination $Dst -Recurse -Force
    Write-Host "Installed: $($Item.Name) -> $Dst"
}
