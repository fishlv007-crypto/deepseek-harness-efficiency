[CmdletBinding()]
param(
  [string]$SkillsRoot = (Join-Path $env:USERPROFILE ".dsh\skills")
)

$ErrorActionPreference = "Stop"
$src = $PSScriptRoot
$skillName = "deepseek-harness-efficiency"
$dst = Join-Path $SkillsRoot $skillName

if (-not (Test-Path -LiteralPath (Join-Path $src "SKILL.md"))) {
  throw "SKILL.md was not found beside install.ps1. Run this script from the repository checkout."
}

New-Item -ItemType Directory -Force -Path $SkillsRoot | Out-Null
$backupRoot = Join-Path (Split-Path -Parent $SkillsRoot) "skill-backups"
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"

if (Test-Path -LiteralPath $dst) {
  New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
  $backup = Join-Path $backupRoot ("deepseek-harness-efficiency-backup-" + $stamp)
  Move-Item -LiteralPath $dst -Destination $backup
  Write-Host "Backed up existing version to: $backup"
}

$legacy = Join-Path $SkillsRoot "gaoxiao"
if (Test-Path -LiteralPath $legacy) {
  New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
  $legacyBackup = Join-Path $backupRoot ("gaoxiao-legacy-" + $stamp)
  Move-Item -LiteralPath $legacy -Destination $legacyBackup
  Write-Host "Moved legacy gaoxiao install to: $legacyBackup"
}

New-Item -ItemType Directory -Force -Path $dst | Out-Null
$items = @("SKILL.md", "references", "scripts", "templates", "README.md", "LICENSE", "CHANGELOG.md")
foreach ($item in $items) {
  $sourceItem = Join-Path $src $item
  if (Test-Path -LiteralPath $sourceItem) {
    Copy-Item -LiteralPath $sourceItem -Destination (Join-Path $dst $item) -Recurse -Force
  }
}

Write-Host "Installed the DeepSeek Harness Efficiency Skill to: $dst"
Write-Host "Open a new DSH session, then type /deepseek-harness-efficiency or say: use the Gaoxiao Skill ..."
