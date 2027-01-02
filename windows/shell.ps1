# CyberClaude for PowerShell (5.1 and 7), loaded from the `cyberclaude` block in your profile.
# The Windows version of shell/*.zsh: every part has a switch, see `cyber`.
# Keep this file plain ASCII: Windows PowerShell 5.1 misreads anything else.

# Only for a window you type in: not for scripts, pipes or the shells Claude Code starts.
if ($env:CLAUDECODE -or [Console]::IsOutputRedirected -or [Console]::IsInputRedirected) { return }
$cyArgs = [Environment]::GetCommandLineArgs()
if (($cyArgs -match '^[-/](c|command|f|file|e|ec|enc|encodedcommand|noni\w*)$') -and -not ($cyArgs -match '^[-/]noe')) { return }

$global:Cyber = @{
    Root = Split-Path -Parent $PSScriptRoot; Set = @{}; Lines = $null
    Cmd = ''; Typed = ''; Watch = $null; Busy = $null; Runspace = $null; Player = $null
    E = [string][char]27; Bel = [string][char]7
    Config = Join-Path $(if ($env:XDG_CONFIG_HOME) { $env:XDG_CONFIG_HOME } else { "$env:USERPROFILE\.config" }) 'cyberclaude'
    Cache = Join-Path $(if ($env:XDG_CACHE_HOME) { $env:XDG_CACHE_HOME } else { "$env:USERPROFILE\.cache" }) 'cyberclaude'
    Term = $(if ($env:TERM_PROGRAM -eq 'WezTerm') { 'wezterm' } elseif ($env:WT_SESSION) { 'wt' } else { '' })
    # programs that stay open on purpose: no done alert or busy tab for these
    NoAlert = 'rain', 'vim', 'nvim', 'vi', 'nano', 'less', 'more', 'man', 'ssh', 'claude', 'fzf', 'bat', 'yazi', 'y',
        'python', 'py', 'node', 'powershell', 'pwsh', 'cmd', 'wsl', 'bash', 'cyber'
}
$env:CYBER_HOME = $Cyber.Root
foreach ($cyDir in "$($Cyber.Root)\bin", "$env:USERPROFILE\.local\bin") {
    if (($env:PATH -split ';') -notcontains $cyDir) { $env:PATH = $env:PATH.TrimEnd(';') + ';' + $cyDir }
}

# ---- settings: ~/.config/cyberclaude/settings.conf; $env:CYBER_SOUND='off' and the like win over it -------
if (Test-Path "$($Cyber.Config)\settings.conf") {
    foreach ($cyLine in [IO.File]::ReadAllLines("$($Cyber.Config)\settings.conf")) {
        if (($cyLine -split '#')[0] -match '^\s*([\w.]+)\s*=\s*(\S+)') { $Cyber.Set[$Matches[1]] = $Matches[2] }
    }
}
function global:Get-CyberSetting([string]$Name, [string]$Default = 'on') {
    $own = [Environment]::GetEnvironmentVariable('CYBER_' + $Name.ToUpper().Replace('.', '_'))
    if ($own) { $own } elseif ($Cyber.Set[$Name]) { $Cyber.Set[$Name] } else { $Default }
}
function global:Test-CyberOn([string]$Name) { (Get-CyberSetting $Name) -ne 'off' }

# ---- helpers --------------------------------------------------------------------------------------------
function global:Invoke-CyberPython {
    $exe, $first = if ($env:CYBER_PYTHON -and (Test-Path $env:CYBER_PYTHON)) { $env:CYBER_PYTHON, @() } else { 'py', @('-3') }
    # text piped to this function has to be handed on, or Python would wait for the keyboard
    if ($MyInvocation.ExpectingInput) { $input | & $exe @first -X utf8 @args } else { & $exe @first -X utf8 @args }
}
function global:Get-CyberColor([string]$Hex) {
    '{0}[38;2;{1};{2};{3}m' -f $Cyber.E, [Convert]::ToInt32($Hex.Substring(0, 2), 16),
        [Convert]::ToInt32($Hex.Substring(2, 2), 16), [Convert]::ToInt32($Hex.Substring(4, 2), 16)
}
$Cyber.Red = Get-CyberColor 'C5003C'; $Cyber.Cyan = Get-CyberColor '55EAD4'; $Cyber.Yellow = Get-CyberColor 'F3E600'
$Cyber.Text = Get-CyberColor 'D6E2E8'; $Cyber.Grey = Get-CyberColor '7A7F90'; $Cyber.Dim = Get-CyberColor '4A4E5C'
$Cyber.Deep = Get-CyberColor '880425'; $Cyber.R = "$($Cyber.E)[0m"

# Text that goes into an escape code loses its control characters first, so a folder name or
# command can't smuggle in codes of its own.
function global:Get-CyberClean([string]$Text) { $Text -replace '[\x00-\x1f\x7f-\x9f]', '' }
function global:Write-CyberCode([string]$Text) { $Host.UI.Write($Text) }
function global:Set-CyberVar([string]$Name, [string]$Value) {   # a WezTerm "user variable", read by windows/wezterm.lua
    if ($Cyber.Term -eq 'wezterm') {
        Write-CyberCode ("{0}]1337;SetUserVar={1}={2}{3}" -f $Cyber.E, $Name, [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($Value)), $Cyber.Bel)
    }
}
function global:Get-CyberHere {
    if ($PWD.Path -eq $env:USERPROFILE) { return '~' }
    $leaf = Split-Path -Leaf $PWD.Path
    if ($leaf) { $leaf } else { $PWD.Path }
}
function global:Get-CyberFirst([string]$Line) {   # `& "C:\x\foo.exe" a b` -> foo
    if ($Line -match '^\s*[&.]?\s*(?:"([^"]+)"|''([^'']+)''|([^\s;|&]+))') {
        ((@($Matches[1], $Matches[2], $Matches[3]) | Where-Object { $_ } | Select-Object -First 1) -split '[\\/]')[-1] -replace '\.(exe|cmd|bat|ps1)$', ''
    }
}
function global:Get-CyberAgo([int]$Seconds) {
    if ($Seconds -lt 60) { "${Seconds}s" } elseif ($Seconds -lt 3600) { "$([Math]::Floor($Seconds / 60))m" }
    else { '{0}h {1:00}m' -f [Math]::Floor($Seconds / 3600), [Math]::Floor($Seconds % 3600 / 60) }
}
function global:Test-CyberQuiet {   # quiet.hours = 23-08
    if ((Get-CyberSetting 'quiet.hours' 'off') -notmatch '^(\d{1,2})-(\d{1,2})$') { return $false }
    $from = [int]$Matches[1]; $to = [int]$Matches[2]; $now = (Get-Date).Hour
    if ($from -lt $to) { $now -ge $from -and $now -lt $to } else { $now -ge $from -or $now -lt $to }
}
function global:Test-CyberQuietDir {   # a .cyberquiet file here or in any folder above: no jokes
    if ($PWD.Provider.Name -ne 'FileSystem') { return $false }
    $d = $PWD.ProviderPath
    while ($d) {
        if ([IO.File]::Exists([IO.Path]::Combine($d, '.cyberquiet'))) { return $true }
        $d = [IO.Path]::GetDirectoryName($d)
    }
    $false
}
function global:Get-CyberLine([string]$Kind) {   # a random line; the cache is remade when the lines change
    if (-not $Cyber.Lines) {
        $cache = "$($Cyber.Cache)\lines.json"
        $newest = @("$($Cyber.Root)\claude\plugin\cyberclaude\hooks\lines.ts", "$($Cyber.Config)\lines.json") |
            Where-Object { [IO.File]::Exists($_) } | ForEach-Object { [IO.File]::GetLastWriteTimeUtc($_) } | Sort-Object | Select-Object -Last 1
        if (-not [IO.File]::Exists($cache) -or [IO.File]::GetLastWriteTimeUtc($cache) -lt $newest) {
            $null = Invoke-CyberPython "$($Cyber.Root)\shell\lines.py" --json $cache
        }
        $Cyber.Lines = [IO.File]::ReadAllText($cache) | ConvertFrom-Json
    }
    $Cyber.Lines.$Kind | Get-Random
}
function global:Invoke-CyberSound([string]$Name) {
    $file = "$($Cyber.Root)\windows\generated\$Name.wav"
    if ((Test-CyberOn 'sound') -and [IO.File]::Exists($file)) {
        $Cyber.Player = New-Object Media.SoundPlayer $file
        $Cyber.Player.Play()   # in the background
    }
}
function global:Test-CyberInFront {   # is a terminal the window you're looking at?
    if (-not ('CyberClaude.Win' -as [type])) {
        Add-Type -Namespace CyberClaude -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern System.IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(System.IntPtr h, out uint pid);
'@
    }
    $id = [uint32]0
    $null = [CyberClaude.Win]::GetWindowThreadProcessId([CyberClaude.Win]::GetForegroundWindow(), [ref]$id)
    (Get-Process -Id $id -ErrorAction Ignore).ProcessName -in 'WindowsTerminal', 'wezterm-gui'
}

# ---- busy tab: WezTerm colors the tab red itself; Windows Terminal gets its red-ring "working" mark after 3 s --
function global:Start-CyberBusy([string]$First) {
    if ($First -in $Cyber.NoAlert -or -not (Test-CyberOn 'tabcolor')) { return }
    if ($Cyber.Term -eq 'wezterm') { Set-CyberVar 'cyber_busy' ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()) }
    elseif ($Cyber.Term -eq 'wt') {
        if (-not $Cyber.Runspace) { $Cyber.Runspace = [RunspaceFactory]::CreateRunspace(); $Cyber.Runspace.Open() }
        $stop = New-Object Threading.ManualResetEvent $false
        $ps = [PowerShell]::Create(); $ps.Runspace = $Cyber.Runspace
        $null = $ps.AddScript('param($stop) if (-not $stop.WaitOne(3000)) { [Console]::Write([char]27 + "]9;4;3;0" + [char]7); $true }').AddArgument($stop)
        $Cyber.Busy = @{ Stop = $stop; PS = $ps; Wait = $ps.BeginInvoke() }
    }
}
function global:Stop-CyberBusy {
    if ($Cyber.Term -eq 'wezterm') { Set-CyberVar 'cyber_busy' '' }
    elseif ($Cyber.Busy) {
        $b = $Cyber.Busy; $Cyber.Busy = $null
        $null = $b.Stop.Set()
        if ($b.PS.EndInvoke($b.Wait)) { Write-CyberCode "$($Cyber.E)]9;4;0;0$($Cyber.Bel)" }
        $b.PS.Dispose(); $b.Stop.Dispose()
    }
}

# ---- around every command -------------------------------------------------------------------------------
function global:Invoke-CyberPreexec([string]$Line) {
    $Cyber.Typed = $Line
    if (-not $Line.Trim()) { $Cyber.Cmd = ''; return }
    $Cyber.Cmd = $Line.Trim()
    $first = Get-CyberFirst $Cyber.Cmd
    $dot = [char]0xB7
    if (Test-CyberOn 'titles') {
        $short = Get-CyberClean (($Cyber.Cmd -split "`n")[0])
        if ($short.Length -gt 30) { $short = $short.Substring(0, 29) + [char]0x2026 }
        $Host.UI.RawUI.WindowTitle = Get-CyberClean "$(Get-CyberHere) $dot $short"
    }
    Set-CyberVar 'cyber_cmd' "$first"
    Write-CyberCode "$($Cyber.E)]133;C$($Cyber.Bel)"
    Start-CyberBusy $first
    $Cyber.LastError = if ($Error.Count) { $Error[0] }   # to tell this command's error from an older one
    $Cyber.Watch = [Diagnostics.Stopwatch]::StartNew()
}

function global:Invoke-CyberPrecmd([bool]$Ok, $Code) {
    $E = $Cyber.E; $Bel = $Cyber.Bel; $dot = [char]0xB7
    if ($Cyber.Cmd) {
        $cmd = $Cyber.Cmd; $Cyber.Cmd = ''; $first = Get-CyberFirst $cmd
        $took = [int][Math]::Floor($Cyber.Watch.Elapsed.TotalSeconds)
        Stop-CyberBusy
        Set-CyberVar 'cyber_cmd' ''
        Write-CyberCode "$E]133;D;$([int](-not $Ok))$Bel"
        $quietDir = Test-CyberQuietDir
        $top = if ($Error.Count) { $Error[0] }
        $missing = -not $Ok -and -not [object]::ReferenceEquals($top, $Cyber.LastError) -and $top.FullyQualifiedErrorId -eq 'CommandNotFoundException'

        if ($first -eq 'claude' -and $took -ge 20 -and (Test-CyberOn 'jackout') -and -not $quietDir) {
            # after a Claude session (20 s or longer)
            Write-Host "$($Cyber.Grey)$([char]0x259A) $((Get-CyberLine 'jackout').Replace('{time}', (Get-CyberAgo $took)))$($Cyber.R)"
        } elseif ($missing -and (Test-CyberOn 'notfound')) {
            $typo = Get-CyberClean ([string]$top.TargetObject)
            $joke = if (-not $quietDir) { " $dot $(Get-CyberLine 'not_found')" }
            Write-Host "$($Cyber.Red)$([char]0x2718)$($Cyber.R) $($Cyber.Text)$typo$($Cyber.Dim): command not found$joke$($Cyber.R)"
            $hit = Get-CyberGuess $typo
            if ($hit) { Write-Host "$($Cyber.Dim)  did you mean $($Cyber.Yellow)$hit$($Cyber.Dim)?$($Cyber.R)" }
        } elseif (-not $Ok -and -not $missing -and (Test-CyberOn 'errors') -and -not $quietDir -and $Code -notin -1073741510, 130) {
            # sarcastic line on failure (not for Ctrl-C); the exit code only when a program set it
            $program = Get-Command $first -CommandType Application -ErrorAction Ignore | Select-Object -First 1
            $exit = if ($program -and $Code) { "exit $Code $dot " }
            Write-Host "$($Cyber.Red)$([char]0x2718)$($Cyber.R) $($Cyber.Dim)$exit$(Get-CyberLine 'shell_errors')$($Cyber.R)"
        }

        # small ping when a long command ends while you're in another app
        if ($took -ge [int](Get-CyberSetting 'alert.after' '30') -and $Cyber.Term -and $first -notin $Cyber.NoAlert -and
            (Test-CyberOn 'alert') -and -not (Test-CyberQuiet) -and -not (Test-CyberInFront)) {
            $word = if ($Ok) { 'Job done, choom' } else { 'Flatlined, choom' }
            $short = ($cmd -split "`n")[0]; if ($short.Length -gt 40) { $short = $short.Substring(0, 39) + [char]0x2026 }
            if ($Cyber.Term -eq 'wezterm') { Write-CyberCode "$E]9;$(Get-CyberClean "$word $dot $short $dot ${took}s")$Bel" }
            else { Write-CyberCode $Bel }   # Windows Terminal: flashes the taskbar button
            Invoke-CyberSound 'done'
        }
    }
    if ($Cyber.Idle) { $Cyber.Idle.Restart() }
    if (Test-CyberOn 'titles') { $Host.UI.RawUI.WindowTitle = Get-CyberClean (Get-CyberHere) }
    # tell the terminal which folder this is (new tabs and splits open there) and where the prompt starts
    if ($PWD.Provider.Name -eq 'FileSystem') {
        if ($Cyber.Term -eq 'wezterm') { Write-CyberCode "$E]7;$(([Uri]$PWD.ProviderPath).AbsoluteUri)$Bel" }
        elseif ($Cyber.Term -eq 'wt') { Write-CyberCode "$E]9;9;`"$(Get-CyberClean $PWD.ProviderPath)`"$Bel" }
    }
    Write-CyberCode "$E]133;A$Bel"
}

function global:Get-CyberGuess([string]$Typo) {   # the closest command name to a typo
    $names = New-Object 'Collections.Generic.List[string]'
    foreach ($c in Get-Command -CommandType Alias, Function, Cmdlet -ListImported -ErrorAction Ignore) {
        if ($c.Name -notmatch 'Cyber|:$') { $names.Add($c.Name) }
    }
    foreach ($dir in ($env:PATH -split ';' | Where-Object { $_ -and [IO.Directory]::Exists($_) } | Select-Object -Unique)) {
        try {
            foreach ($f in [IO.Directory]::GetFiles($dir)) {
                if ($f -match '\.(exe|cmd|bat|ps1)$') { $names.Add([IO.Path]::GetFileNameWithoutExtension($f)) }
            }
        } catch { }   # a folder you can't read
    }
    $names | Invoke-CyberPython "$($Cyber.Root)\shell\didyoumean.py" $Typo
}

# ---- ls and cat -------------------------------------------------------------------------------------------
# Only a plain `ls ...` / `cat ...` typed on its own gets the colorful version. In a pipe, a script, or with
# PowerShell options (ls -Recurse, cat -Tail 5) they are the usual Get-ChildItem and Get-Content.
function global:Test-CyberPlain([string]$Name, $Arguments) {
    if ($Cyber.Typed -cnotmatch "^\s*$Name(\s[^|<>;&={}()`$``]*)?$") { return $false }
    foreach ($a in $Arguments) { if ("$a" -cmatch '^-' -and "$a" -cnotmatch '^(-[aAlhrtSR1]+|--[a-z-]+(=.*)?)$') { return $false } }
    $true
}
if ((Test-CyberOn 'ls') -and (Get-Command lsd -CommandType Application -ErrorAction Ignore)) {
    & {
        $kinds = [ordered]@{
            '38;2;197;0;60'    = 'py js mjs cjs ts tsx jsx go rs c h cc cpp hpp swift java kt rb php sh zsh bash fish lua gd cs html css scss vue svelte sql ps1 psm1'
            '38;2;200;211;218' = 'md txt json jsonc toml yaml yml ini cfg conf plist xml csv env'
            '38;2;143;245;230' = 'png jpg jpeg gif svg webp ico psd aseprite mp3 wav ogg flac mp4 mov mkv'
            '38;2;136;4;37'    = 'zip tar gz tgz bz2 xz 7z rar dmg pkg iso msi cab'
            '38;2;74;78;92'    = 'DS_Store pyc log lock tmp bak swp'
            '1;38;2;255;59;92' = 'exe cmd bat com'
        }
        $c = @('di=1;38;2;85;234;212', 'ln=38;2;143;245;230', 'or=38;2;255;59;92', 'mi=38;2;255;59;92', 'ex=1;38;2;255;59;92')
        foreach ($k in $kinds.Keys) { foreach ($x in $kinds[$k] -split ' ') { $c += "*.$x=$k" } }
        $env:LS_COLORS = $c -join ':'
    }
    Remove-Item Alias:ls -Force -ErrorAction Ignore
    function global:ls { if (Test-CyberPlain 'ls' $args) { lsd.exe @args } else { Get-ChildItem @args } }
    function global:ll { lsd.exe -l @args }
    function global:la { lsd.exe -lA @args }
    function global:lt { lsd.exe --tree --depth 2 @args }
}
$env:BAT_CONFIG_DIR = "$($Cyber.Root)\extras\bat"
if ((Test-CyberOn 'cat') -and (Get-Command bat -CommandType Application -ErrorAction Ignore)) {
    Remove-Item Alias:cat -Force -ErrorAction Ignore
    function global:cat {
        if ($args.Count -and -not ("$args" -match '(^|\s)-') -and (Test-CyberPlain 'cat' $args)) { bat.exe --paging=never @args }
        elseif ($MyInvocation.ExpectingInput) { $input | Get-Content @args }
        else { Get-Content @args }
    }
}
if (-not (Get-Command touch -ErrorAction Ignore)) {   # for `touch .cyberquiet`
    function global:touch {
        foreach ($f in $args) {
            $p = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($f)
            if (Test-Path -LiteralPath $p) { (Get-Item -LiteralPath $p -Force).LastWriteTime = Get-Date } else { [IO.File]::WriteAllText($p, '') }
        }
    }
}
function global:rain { Invoke-CyberPython "$($Cyber.Root)\windows\rain.py" }
if (Get-Command yazi -CommandType Application -ErrorAction Ignore) {   # y: browse, quit, and you're in that folder
    if (-not (Test-Path "$env:APPDATA\yazi")) { $env:YAZI_CONFIG_HOME = "$($Cyber.Root)\extras\yazi" }
    function global:y {
        $tmp = [IO.Path]::GetTempFileName()
        yazi.exe @args --cwd-file="$tmp"
        $to = [IO.File]::ReadAllText($tmp).Trim()
        if ($to -and $to -ne $PWD.Path) { Set-Location -LiteralPath $to }
        Remove-Item -LiteralPath $tmp -Force
    }
}

# ---- typing: colors, ghost suggestions, fzf ---------------------------------------------------------------
if (-not (Get-Module PSReadLine)) { Import-Module PSReadLine -ErrorAction Ignore }
$cyRL = Get-Module PSReadLine | Select-Object -First 1
if ($cyRL -and (Test-CyberOn 'typing')) {
    $cyColors = @{
        Command = '#55EAD4'; Keyword = '#C5003C'; Parameter = '#C5003C'; String = '#8FF5E6'; Operator = '#C5003C'
        Variable = '#D6E2E8'; Number = '#E8C96B'; Type = '#6FA8FF'; Member = '#D6E2E8'; Comment = '#4A4E5C'
        Default = '#D6E2E8'; Error = '#FF3B5C'; Emphasis = '#F3E600'; ContinuationPrompt = '#880425'
    }
    if ($cyRL.Version -ge [version]'2.1.0') { $cyColors.InlinePrediction = '#4A4E5C' }
    Set-PSReadLineOption -Colors $cyColors
    if ($cyRL.Version -ge [version]'2.1.0') {
        # ghost suggestions from your history: right arrow accepts
        try { Set-PSReadLineOption -PredictionSource History -ErrorAction Stop } catch { }
    }
}
if ($cyRL -and (Test-CyberOn 'fzf') -and (Get-Command fzf -CommandType Application -ErrorAction Ignore)) {
    $env:FZF_DEFAULT_OPTS = '--height=40% --layout=reverse --border=rounded --info=inline ' +
        '--color=bg+:#1A1A24,bg:-1,fg:#C8D3DA,fg+:#F2F6F8,hl:#C5003C,hl+:#FF3B5C,border:#880425,prompt:#55EAD4 ' +
        '--color=pointer:#F3E600,marker:#55EAD4,spinner:#55EAD4,info:#4A4E5C,header:#55EAD4,gutter:-1,query:#F2F6F8'
    function global:Invoke-CyberFzf([string[]]$Items, [string[]]$Options) {
        $OutputEncoding = New-Object Text.UTF8Encoding $false
        $before = [Console]::OutputEncoding
        try { [Console]::OutputEncoding = $OutputEncoding; $Items | fzf.exe @Options } finally { [Console]::OutputEncoding = $before }
    }
    function global:Update-CyberPrompt {   # redraw the prompt; its symbols need UTF-8 on the way out
        $before = [Console]::OutputEncoding
        try {
            [Console]::OutputEncoding = New-Object Text.UTF8Encoding $false
            [Microsoft.PowerShell.PSConsoleReadLine]::InvokePrompt()
        } finally { [Console]::OutputEncoding = $before }
    }
    Set-PSReadLineKeyHandler -Chord Ctrl+r -BriefDescription 'CyberClaude history' -ScriptBlock {
        $line = ''; $cursor = 0
        [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cursor)
        $file = (Get-PSReadLineOption).HistorySavePath
        if (-not [IO.File]::Exists($file)) { return }
        $all = [IO.File]::ReadAllLines($file); [Array]::Reverse($all)
        $seen = New-Object 'Collections.Generic.HashSet[string]'
        $pick = Invoke-CyberFzf @($all | Where-Object { $_ -and $seen.Add($_) }) @('--scheme=history', "--query=$(if ($PSVersionTable.PSVersion.Major -lt 7) { $line.Replace('"', '\"') } else { $line })")
        Update-CyberPrompt
        if ($pick) { [Microsoft.PowerShell.PSConsoleReadLine]::Replace(0, $line.Length, "$pick") }
    }
    Set-PSReadLineKeyHandler -Chord Ctrl+t -BriefDescription 'CyberClaude files' -ScriptBlock {
        $root = $PWD.ProviderPath.TrimEnd('\') + '\'
        $files = @(Get-ChildItem -Recurse -Depth 6 -File -ErrorAction Ignore | Select-Object -First 20000 |
            ForEach-Object { $_.FullName.Replace($root, '') } | Where-Object { $_ -notmatch '(^|\\)(\.git|node_modules)\\' })
        $pick = Invoke-CyberFzf $files @('--preview=bat --color=always --style=numbers --line-range=:200 {}')
        Update-CyberPrompt
        if ($pick) { [Microsoft.PowerShell.PSConsoleReadLine]::Insert($(if ("$pick" -match '[\s''&;()]') { "'" + "$pick".Replace("'", "''") + "'" } else { "$pick" })) }
    }
}

# ---- rain.idle: the rain starts by itself after some minutes at an empty prompt -----------------------------
# The idle check can't run the rain itself: PSReadLine is waiting for a key at that moment and would take the
# one that should stop the rain. So it presses F24 (a key no keyboard has), and F24 is what runs the rain.
if ($cyRL -and (Get-CyberSetting 'rain.idle' 'off') -match '^\d+(\.\d+)?$' -and [double]$Matches[0] -gt 0) {
    $Cyber.IdleAfter = [double]$Matches[0] * 60
    $Cyber.Idle = [Diagnostics.Stopwatch]::StartNew()
    function global:Send-CyberRainKey {
        if (-not ('CyberClaude.Key' -as [type])) {
            Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
namespace CyberClaude { public static class Key {
    [StructLayout(LayoutKind.Explicit)] struct Rec {
        [FieldOffset(0)] public ushort Type; [FieldOffset(4)] public int Down; [FieldOffset(8)] public ushort Repeat;
        [FieldOffset(10)] public ushort Vk; [FieldOffset(12)] public ushort Scan; [FieldOffset(14)] public ushort Ch; [FieldOffset(16)] public uint Ctrl; }
    [DllImport("kernel32.dll")] static extern IntPtr GetStdHandle(int n);
    [DllImport("kernel32.dll", EntryPoint = "WriteConsoleInputW")] static extern bool Write(IntPtr h, Rec[] r, uint n, out uint done);
    public static void F24() { uint n; Rec d = new Rec { Type = 1, Down = 1, Repeat = 1, Vk = 0x87 }; Rec u = d; u.Down = 0;
        Write(GetStdHandle(-10), new[] { d, u }, 2, out n); }
} }
'@
        }
        [CyberClaude.Key]::F24()
    }
    function global:Invoke-CyberIdle {
        if ($Cyber.Idle.Elapsed.TotalSeconds -lt $Cyber.IdleAfter) { return }
        $line = ''; $cursor = 0
        [Microsoft.PowerShell.PSConsoleReadLine]::GetBufferState([ref]$line, [ref]$cursor)
        $Cyber.Idle.Restart()   # half-typed command, or you're in another app: look again later
        if (-not $line -and (Test-CyberInFront)) { Send-CyberRainKey }
    }
    Set-PSReadLineKeyHandler -Chord F24 -BriefDescription 'CyberClaude idle rain' -ScriptBlock {
        $exe, $first = if ($env:CYBER_PYTHON -and (Test-Path $env:CYBER_PYTHON)) { $env:CYBER_PYTHON, '' } else { 'py', '-3 ' }
        Start-Process $exe -ArgumentList "$first-X utf8 `"$($Cyber.Root)\windows\rain.py`"" -NoNewWindow -Wait
        $Cyber.Idle.Restart()
    }
    $null = Register-EngineEvent -SourceIdentifier PowerShell.OnIdle -SupportEvent -Action { try { Invoke-CyberIdle } catch { } }
}

# ---- prompt ------------------------------------------------------------------------------------------------
if ((Test-CyberOn 'prompt') -and (Get-Command starship -CommandType Application -ErrorAction Ignore)) {
    $env:STARSHIP_CONFIG = "$($Cyber.Root)\prompt\starship.toml"
    Invoke-Expression (& starship.exe init powershell --print-full-init | Out-String)
}
$Cyber.Prompt = $function:prompt
function global:prompt {
    $ok = $?; $code = $global:LASTEXITCODE
    try { Invoke-CyberPrecmd $ok $code } catch { }
    $global:LASTEXITCODE = $code
    # hand the result of your command on to the real prompt (Starship's marker turns red on a failure)
    if ($ok) { $null = 1 } else { Write-Error '' -ErrorAction Ignore }
    & $Cyber.Prompt
}
if ($cyRL) {
    $Cyber.ReadLine = $cyRL.ExportedFunctions['PSConsoleHostReadLine'].ScriptBlock
    function global:PSConsoleHostReadLine {
        $line = & $Cyber.ReadLine
        try { Invoke-CyberPreexec $line } catch { }
        $line
    }
}

# ---- a new window: the welcome line and the jack-in blip -----------------------------------------------------
if ($Cyber.Term) {
    if (Test-CyberOn 'welcome') {
        $env:CYBER_WELCOME_TIMED = Get-CyberSetting 'welcome.timed'
        $env:CYBER_WELCOME_HINT = Get-CyberSetting 'welcome.hint'
        $env:CYBER_UPDATE_CHECK = Get-CyberSetting 'update.check'
        Invoke-CyberPython "$($Cyber.Root)\shell\welcome.py"
        Remove-Item Env:CYBER_WELCOME_TIMED, Env:CYBER_WELCOME_HINT, Env:CYBER_UPDATE_CHECK -ErrorAction Ignore
        # once a day, in the background: is there a newer version? (shown under the welcome line next time)
        $cyLatest = "$($Cyber.Cache)\latest"
        if ((Test-CyberOn 'update.check') -and $env:CYBER_PYTHON -and
            (-not (Test-Path $cyLatest) -or (Get-Item $cyLatest).LastWriteTime -lt (Get-Date).AddDays(-1))) {
            Start-Process -WindowStyle Hidden $env:CYBER_PYTHON -ArgumentList '-I', "`"$($Cyber.Root)\shell\update_check.py`""
        }
    }
    if (-not $env:CYBER_NESTED -and -not (Test-CyberQuiet)) { Invoke-CyberSound 'jackin' }
    $env:CYBER_NESTED = '1'
}
Remove-Variable cyArgs, cyDir, cyLine, cyRL, cyColors, cyLatest -ErrorAction Ignore
