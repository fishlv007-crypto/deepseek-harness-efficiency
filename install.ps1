[CmdletBinding()]
param(
  [string]$SkillsRoot = (Join-Path $env:USERPROFILE ".dsh\skills")
)

$ErrorActionPreference = "Stop"
$src = $PSScriptRoot
$dst = Join-Path $SkillsRoot "gaoxiao"

if (-not (Test-Path -LiteralPath (Join-Path $src "SKILL.md"))) {
  throw "SKILL.md was not found beside install.ps1. Run this script from the repository checkout."
}

New-Item -ItemType Directory -Force -Path $SkillsRoot | Out-Null

if (Test-Path -LiteralPath $dst) {
  $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
  $backup = Join-Path $SkillsRoot ("gaoxiao-backup-" + $stamp)
  Move-Item -LiteralPath $dst -Destination $backup
  Write-Host "Backed up existing skill to: $backup"
}

New-Item -ItemType Directory -Force -Path $dst | Out-Null
$items = @("SKILL.md", "references", "scripts", "templates", "README.md", "LICENSE", "CHANGELOG.md")
foreach ($item in $items) {
  $sourceItem = Join-Path $src $item
  if (Test-Path -LiteralPath $sourceItem) {
    Copy-Item -LiteralPath $sourceItem -Destination (Join-Path $dst $item) -Recurse -Force
  }
}

Write-Host "Installed the gaoxiao skill to: $dst"
Write-Host "Open a new DSH session, then type /gaoxiao or say: use Gaoxiao Skill ..."
