# CyberClaude installer for Windows: PowerShell + Windows Terminal and/or WezTerm, and Claude Code.
#
#   powershell -ExecutionPolicy Bypass -File install.ps1            asks before anything that downloads or changes defaults
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Yes       the same, answering yes to every question
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Update    re-apply after a pull (no questions, nothing downloaded)
#
# Safe to run again. `cyber uninstall` (uninstall.ps1) takes it all back out. Copies of the files it
# edits are kept in ~\.config\cyberclaude\before. No admin rights needed.
# Keep this file plain ASCII: Windows PowerShell 5.1 misreads anything else.
param([switch]$Yes, [switch]$Update)

$Root = $PSScriptRoot
$Config = Join-Path $(if ($env:XDG_CONFIG_HOME) { $env:XDG_CONFIG_HOME } else { "$env:USERPROFILE\.config" }) 'cyberclaude'
$Before = "$Config\before"
$Documents = if ($env:CYBER_DOCUMENTS) { $env:CYBER_DOCUMENTS } else { [Environment]::GetFolderPath('MyDocuments') }
$Utf8 = New-Object Text.UTF8Encoding $false
$E = [char]27; $R = "$E[0m"; $Red = "$E[38;2;197;0;60m"; $Cyan = "$E[38;2;85;234;212m"; $Yel = "$E[38;2;243;230;0m"
$Grey = "$E[38;2;122;127;144m"; $Dim = "$E[38;2;74;78;92m"
function Say($t) { Write-Host "$Yel$([char]0x259A)$R $t" }
function Ok($t) { Write-Host "  $Cyan$([char]0x2713)$R $t" }
function Skip($t) { Write-Host "  $Dim$([char]0xB7)$R $Grey$t$R" }
function Warn($t) { Write-Host "  $Red$([char]0x2718)$R $t" }
function Ask($q) {
    if ($Update) { return $false }
    if ($Yes) { return $true }
    if ([Console]::IsInputRedirected) { return $false }
    (Read-Host "  $Yel?$R $q $Dim[y/N]$R") -match '^(y|yes)$'
}
function Have($c) { [bool](Get-Command $c -CommandType Application -ErrorAction Ignore) }
function Keep($file, $name) {   # a copy of the file as it was before CyberClaude, made once
    if ((Test-Path $file) -and -not (Test-Path "$Before\$name")) { Copy-Item $file "$Before\$name" }
}

Write-Host "`n$Yel$([char]0x259A) CYBERCLAUDE$R $Grey$(if ($Update) { 'update' } else { 'install' })$R`n"

# ---- 1. Python (the cyber command and the status line are Python) ------------------------------------
$Python = $null
foreach ($try in @('py', '-3'), @('python')) {
    if (Have $try[0]) {
        $rest = @($try | Select-Object -Skip 1)
        $found = & $try[0] @rest -c 'import sys; print(sys.executable) if sys.version_info >= (3, 11) else None'   # no double quotes: 5.1 drops them
        if ($LASTEXITCODE -eq 0 -and $found) { $Python = "$found".Trim(); break }
    }
}
if (-not $Python) { Warn 'Python 3.11 or newer is needed. Get it with: winget install Python.Python.3.13   then run this again.'; exit 1 }
$null = New-Item -ItemType Directory -Force $Config, $Before
$env:PATH += ";$env:USERPROFILE\.local\bin"

# ---- 2. tools ------------------------------------------------------------------------------------------
Say 'Tools'
$missing = @('starship', 'lsd', 'bat', 'fzf' | Where-Object { if (Have $_) { Ok $_ } else { $_ } })
if ($missing) {
    if (Ask "Download $($missing -join ', ') from their GitHub releases (checksums checked, into ~\.local\bin)?") {
        & $Python -X utf8 "$Root\tools\fetch.py" @missing
        if ($LASTEXITCODE) { Warn 'some downloads failed: try  cyber fetch  later' }
    } else { Skip "skipped: $($missing -join ', ') (the parts that need them stay off; cyber fetch gets them later)" }
}
$fonts = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Windows\Fonts", "$env:WINDIR\Fonts" -Filter '*Nerd*' -ErrorAction Ignore
if ($fonts) { Ok 'a Nerd Font' }
elseif (Ask 'Install the JetBrains Mono Nerd Font, just for you (the prompt''s icons need it in Windows Terminal)?') { & $Python -X utf8 "$Root\tools\fetch.py" font }
else { Skip 'no Nerd Font: icons show as boxes in Windows Terminal (cyber fetch font gets it; WezTerm has its own)' }
$rl = Get-Module PSReadLine -ListAvailable | Sort-Object Version | Select-Object -Last 1
if ($rl.Version -ge [version]'2.1.0') { Ok "PSReadLine $($rl.Version) (ghost suggestions)" }
elseif (Ask "Update PSReadLine from the PowerShell Gallery, just for you (yours is $($rl.Version); ghost suggestions need 2.1)?") {
    try {
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        $null = Install-PackageProvider NuGet -MinimumVersion 2.8.5.201 -Scope CurrentUser -Force -ErrorAction Stop
        Install-Module PSReadLine -Scope CurrentUser -Force -SkipPublisherCheck -AllowClobber -ErrorAction Stop
        Ok 'PSReadLine updated'
    } catch { Warn "couldn't update PSReadLine: $($_.Exception.Message)" }
} else { Skip 'no ghost suggestions: they need a newer PSReadLine' }

# ---- 3. settings -----------------------------------------------------------------------------------------
Say 'Settings'
if (Test-Path "$Config\settings.conf") { Ok "kept your settings ($Config\settings.conf)" }
else { $null = & $Python -X utf8 "$Root\bin\cyber" reset; Ok "default settings written ($Config\settings.conf)" }

# ---- 4. PowerShell -----------------------------------------------------------------------------------------
Say 'PowerShell'
$q = { param($s) "'" + $s.Replace("'", "''") + "'" }
$block = @(
    '# >>> cyberclaude >>>'
    '# CyberClaude (Night City terminal skin). Settings: run `cyber`. Remove: `cyber uninstall`.'
    "`$env:CYBER_PYTHON = $(& $q $Python)"
    "if (Test-Path -LiteralPath $(& $q "$Root\windows\shell.ps1")) { . $(& $q "$Root\windows\shell.ps1") }"
    '# <<< cyberclaude <<<'
) -join "`r`n"
$targets = @('WindowsPowerShell')
if ((Have pwsh) -or (Test-Path "$Documents\PowerShell")) { $targets += 'PowerShell' }
foreach ($t in $targets) {
    $file = "$Documents\$t\Microsoft.PowerShell_profile.ps1"
    Keep $file "$t-profile.ps1"
    $null = New-Item -ItemType Directory -Force (Split-Path $file)
    $text = ''; $enc = New-Object Text.UTF8Encoding $true   # 5.1 needs the mark to read non-English paths
    if (Test-Path $file) {
        $reader = New-Object IO.StreamReader $file, ([Text.Encoding]::Default), $true   # keeps the file's own encoding
        $text = $reader.ReadToEnd(); $enc = $reader.CurrentEncoding; $reader.Close()
    }
    $text = ([regex]'(?s)\r?\n?# >>> cyberclaude >>>.*?# <<< cyberclaude <<<\r?\n?').Replace($text, "`r`n").TrimEnd()
    [IO.File]::WriteAllText($file, $(if ($text) { "$text`r`n`r`n" }) + "$block`r`n", $enc)
    Ok "$file`: one marked block at the end"
}
$policy = Get-ExecutionPolicy -List | Where-Object { $_.Scope -ne 'Process' -and $_.ExecutionPolicy -ne 'Undefined' } | Select-Object -First 1
if (-not $policy -or $policy.ExecutionPolicy -in 'Restricted', 'AllSigned') {
    if ($policy.Scope -in 'MachinePolicy', 'UserPolicy') { Warn 'your organization blocks PowerShell profiles, so the shell part stays off' }
    elseif (Ask 'Windows blocks PowerShell profiles right now. Allow local scripts for your account (RemoteSigned)?') {
        Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force; Ok 'local scripts allowed for your account'
    } else { Warn 'the profile won''t load until you run: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser' }
}
if (Have lsd) {
    $lsdDir = "$env:USERPROFILE\.config\lsd"
    if (-not (Test-Path $lsdDir) -or (Test-Path "$lsdDir\.cyberclaude")) {
        $null = New-Item -ItemType Directory -Force $lsdDir
        Copy-Item "$Root\extras\lsd\*" $lsdDir -Force
        [IO.File]::WriteAllText("$lsdDir\.cyberclaude", 'made by CyberClaude')
        Ok 'lsd colors'
    } else { Skip "kept your own lsd config ($lsdDir)" }
}
if (Have bat) { $env:BAT_CONFIG_DIR = "$Root\extras\bat"; $null = bat cache --build; if (-not $LASTEXITCODE) { Ok 'bat colors' } }
if (Have git) {
    $include = "$Root\extras\git\cyber.gitconfig".Replace('\', '/')
    Keep "$env:USERPROFILE\.gitconfig" 'gitconfig'
    if (@(git config --global --get-all include.path) -notcontains $include) { git config --global --add include.path $include }
    Ok 'git colors'
}

# ---- 5. terminals ------------------------------------------------------------------------------------------
Say 'Terminals'
& $Python -X utf8 "$Root\windows\make_windows.py" | ForEach-Object { Ok $_ }
$guid = '{c7b2e077-2077-4c0d-9e77-0c1b2e077001}'
$wt = "$env:LOCALAPPDATA\Packages\Microsoft.WindowsTerminal_8wekyb3d8bbwe\LocalState\settings.json"
if (Test-Path $wt) {
    $json = [IO.File]::ReadAllText($wt); $re = [regex]'("defaultProfile"\s*:\s*")([^"]*)(")'
    if ($re.Match($json).Groups[2].Value -eq $guid) { Ok 'CyberClaude is the default Windows Terminal profile' }
    elseif ($re.IsMatch($json) -and (Ask 'Make CyberClaude the default profile in Windows Terminal?')) {
        Keep $wt 'windows-terminal-settings.json'
        [IO.File]::WriteAllText("$Config\wt-default.txt", $re.Match($json).Groups[2].Value)
        [IO.File]::WriteAllText($wt, $re.Replace($json, "`${1}$guid`${3}", 1), $Utf8)
        Ok 'default profile set'
    } else { Skip 'Windows Terminal: pick CyberClaude from the arrow next to the + tab button' }
}
$wezExe = (Have wezterm) -or (Test-Path "$env:ProgramFiles\WezTerm\wezterm.exe")
if (-not $wezExe -and (Have winget) -and (Ask 'Install WezTerm (the better terminal: split panes, live tabs, link picker; Windows may ask for permission)?')) {
    winget install --id wez.wezterm.nightly -e --source winget
    $wezExe = Test-Path "$env:ProgramFiles\WezTerm\wezterm.exe"
}
$mine = "$env:USERPROFILE\.wezterm.lua"; $other = "$env:USERPROFILE\.config\wezterm\wezterm.lua"
$marker = '-- made by CyberClaude'
if ((Test-Path $other) -or ((Test-Path $mine) -and -not [IO.File]::ReadAllText($mine).StartsWith($marker))) {
    Skip 'kept your own WezTerm config. To add CyberClaude, put this line before its `return config`:'
    Write-Host "    $Cyan`dofile([[$Root\windows\wezterm.lua]]).apply(config, [[$Root]])$R"
} else {
    [IO.File]::WriteAllText($mine, (@("$marker (cyber uninstall removes this file). Add your own settings above the last line."
        "local config = require('wezterm').config_builder()"
        "dofile([[$Root\windows\wezterm.lua]]).apply(config, [[$Root]])"
        'return config') -join "`n") + "`n", $Utf8)
    if ($wezExe) { Ok 'WezTerm set up' } else { Skip 'WezTerm is set up for when you install it: winget install wez.wezterm.nightly' }
}

# ---- 6. Claude Code ------------------------------------------------------------------------------------------
Say 'Claude Code'
if (Get-Command claude -ErrorAction Ignore) {
    Keep "$env:USERPROFILE\.claude\settings.json" 'claude-settings.json'
    $null = New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\themes"
    Copy-Item "$Root\claude\theme.json" "$env:USERPROFILE\.claude\themes\cyberclaude.json" -Force; Ok 'color theme'
    if ((claude plugin marketplace list | Out-String) -match 'cyberclaude') { $null = claude plugin marketplace update cyberclaude }
    else { $null = claude plugin marketplace add "$Root\claude\plugin" }
    if ((claude plugin list | Out-String) -match 'cyberclaude@cyberclaude') { $null = claude plugin update cyberclaude@cyberclaude; Ok 'mod updated' }
    else {
        $null = claude plugin install cyberclaude@cyberclaude
        if ($LASTEXITCODE) { Warn 'couldn''t install the mod: try  claude plugin install cyberclaude@cyberclaude' } else { Ok 'mod installed' }
    }
    & $Python -X utf8 "$Root\bin\cyber" apply
    if (-not $LASTEXITCODE) { Ok 'status line and theme set (cyber off claude.statusline / claude.theme to undo)' }
} else { Skip 'Claude Code not found: run this again after installing it (https://claude.com/claude-code)' }

Write-Host "`n$Yel$([char]0x259A)$R Done. Open a new WezTerm or Windows Terminal window (profile CyberClaude), then type $Cyan`cyber$R for settings."
Write-Host "  ${Dim}Undo all of it: cyber uninstall$R`n"
exit 0
