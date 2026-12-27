# Remove CyberClaude from Windows and put your setup back (or: cyber uninstall).
#
#   powershell -ExecutionPolicy Bypass -File uninstall.ps1 [-Yes]
#
# Takes out what install.ps1 added. Downloaded tools (~\.local\bin), the font, PSReadLine and WezTerm
# itself stay, and so do your own lines (~\.config\cyberclaude\lines.json) and this folder.
# Keep this file plain ASCII: Windows PowerShell 5.1 misreads anything else.
param([switch]$Yes)

$Root = $PSScriptRoot
$Config = Join-Path $(if ($env:XDG_CONFIG_HOME) { $env:XDG_CONFIG_HOME } else { "$env:USERPROFILE\.config" }) 'cyberclaude'
$Cache = Join-Path $(if ($env:XDG_CACHE_HOME) { $env:XDG_CACHE_HOME } else { "$env:USERPROFILE\.cache" }) 'cyberclaude'
$Documents = if ($env:CYBER_DOCUMENTS) { $env:CYBER_DOCUMENTS } else { [Environment]::GetFolderPath('MyDocuments') }
$Utf8 = New-Object Text.UTF8Encoding $false
$E = [char]27; $R = "$E[0m"; $Cyan = "$E[38;2;85;234;212m"; $Yel = "$E[38;2;243;230;0m"
function Ok($t) { Write-Host "  $Cyan$([char]0x2713)$R $t" }

Write-Host "`n$Yel$([char]0x259A) CYBERCLAUDE$R uninstall`n"
if (-not $Yes) {
    if ([Console]::IsInputRedirected -or (Read-Host '  Remove CyberClaude from this PC? [y/N]') -notmatch '^(y|yes)$') { '  Nothing changed.'; exit 0 }
}

foreach ($t in 'WindowsPowerShell', 'PowerShell') {
    $file = "$Documents\$t\Microsoft.PowerShell_profile.ps1"
    if (-not (Test-Path $file)) { continue }
    $reader = New-Object IO.StreamReader $file, ([Text.Encoding]::Default), $true
    $text = $reader.ReadToEnd(); $enc = $reader.CurrentEncoding; $reader.Close()
    if ($text -notmatch '# >>> cyberclaude >>>') { continue }
    $text = ([regex]'(?s)\r?\n?# >>> cyberclaude >>>.*?# <<< cyberclaude <<<\r?\n?').Replace($text, "`r`n").Trim("`r", "`n")
    if ($text) { [IO.File]::WriteAllText($file, "$text`r`n", $enc) } else { Remove-Item -LiteralPath $file }
    Ok "$t profile block removed"
}

# Claude Code first needs the settings copies in before\, so it goes before the clean-up below
if (Get-Command claude -ErrorAction Ignore) {
    $null = claude plugin uninstall cyberclaude@cyberclaude
    $null = claude plugin marketplace remove cyberclaude
}
if ($env:CYBER_PYTHON -and (Test-Path $env:CYBER_PYTHON)) { & $env:CYBER_PYTHON -X utf8 "$Root\bin\cyber" unapply } else { & py -3 -X utf8 "$Root\bin\cyber" unapply }
if ($LASTEXITCODE) { Write-Host "  Couldn't put Claude's status line and theme back; your old settings are in $Config\before. Stopped there."; exit 1 }
Remove-Item "$env:USERPROFILE\.claude\themes\cyberclaude.json" -ErrorAction Ignore
Ok 'Claude mod removed, theme and status line put back'

$fragment = "$env:LOCALAPPDATA\Microsoft\Windows Terminal\Fragments\CyberClaude"
if (Test-Path "$fragment\cyberclaude.json") { Remove-Item "$fragment\cyberclaude.json"; Remove-Item $fragment -ErrorAction Ignore; Ok 'Windows Terminal profile removed' }
$wt = "$env:LOCALAPPDATA\Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json"
if ((Test-Path "$Config\wt-default.txt") -and (Test-Path $wt)) {
    $json = [IO.File]::ReadAllText($wt); $old = [IO.File]::ReadAllText("$Config\wt-default.txt").Trim()
    $re = [regex]'("defaultProfile"\s*:\s*")\{c7b2e077-2077-4c0d-9e77-0c1b2e077001\}(")'
    if ($re.IsMatch($json)) { [IO.File]::WriteAllText($wt, $re.Replace($json, "`${1}$old`${2}", 1), $Utf8); Ok 'your default Windows Terminal profile is back' }
}
$mine = "$env:USERPROFILE\.wezterm.lua"
if ((Test-Path $mine) -and [IO.File]::ReadAllText($mine).StartsWith('-- made by CyberClaude')) {
    Move-Item $mine "$mine.cyberclaude-removed" -Force; Ok "WezTerm config set aside (as $mine.cyberclaude-removed, in case you added to it)"
}
$lsdDir = "$env:USERPROFILE\.config\lsd"
if (Test-Path "$lsdDir\.cyberclaude") {
    Remove-Item "$lsdDir\.cyberclaude", "$lsdDir\config.yaml", "$lsdDir\colors.yaml" -ErrorAction Ignore
    if (-not (Get-ChildItem $lsdDir -Force)) { Remove-Item $lsdDir }
    Ok 'lsd colors removed'
}
if (Get-Command git -CommandType Application -ErrorAction Ignore) {
    git config --global --fixed-value --unset-all include.path "$Root\extras\git\cyber.gitconfig".Replace('\', '/')
}
foreach ($f in "$Cache\lines.json", "$Cache\latest") { Remove-Item $f -ErrorAction Ignore }
Get-ChildItem $Config -Force -ErrorAction Ignore | Where-Object Name -in 'settings.conf', 'wt-default.txt', 'before' | Remove-Item -Recurse -Force
Ok "settings removed$(if (Test-Path "$Config\lines.json") { ' (kept your own lines)' })"
Write-Host "`n$Yel$([char]0x259A)$R Done. Open a new tab for a plain shell. This folder ($Root) is yours to delete.`n"
exit 0
