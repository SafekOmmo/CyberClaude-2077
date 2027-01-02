# CyberClaude 2077

**A living Night City behind your chat, and ten Cyberpunk animations while Claude works.** A skin for the Claude desktop app, on Windows and Mac. It dresses up the Code tab, and there's a matching look for your [terminal](#in-the-terminal) if you want it.

<img src="docs/screenshots/night-city.png" width="100%" alt="Night City at sunset: megabuildings, neon signs, two highways, a hologram fish and a pixel-art Claude on his roof">

*The city that runs behind your chat, here at 18:00. [See it move](#the-background-a-city-that-keeps-your-hours). The pictures on this page are at full brightness; the app dims the city so your words stay easy to read.*

I spend most of my day talking to Claude, and the stock look got old. So I gave it a city: rain, neon, a pixel-art Claude in a street jacket, and a pile of sarcastic one-liners. It started in the terminal and has since moved into the desktop app.

Every piece can be switched off on its own, so you can keep the colors and drop the jokes, or the other way round.

## The background: a city that keeps your hours

Rain falls, traffic runs on two highways, searchlights sweep, a hologram fish swims past and Claude sits on his roof. The sky changes every hour with your clock: 24 of them, with a sun and a moon.

<img src="docs/screenshots/city.svg" width="100%" alt="Night City at dusk, the moving backdrop behind the chat">

| 03:00 | 07:00 |
| --- | --- |
| <img src="docs/screenshots/sky-03.svg" width="100%" alt="The city at 03:00 under a high moon"> | <img src="docs/screenshots/sky-07.svg" width="100%" alt="The city at 07:00, the sky turning warm at sunrise"> |
| **13:00** | **21:00** |
| <img src="docs/screenshots/sky-13.svg" width="100%" alt="The city at 13:00 with the sun up"> | <img src="docs/screenshots/sky-21.svg" width="100%" alt="The city at 21:00 with the moon rising"> |

## The animations: a new one for each run

While Claude works, one of these ten plays in the running line, next to the time, tokens and thinking time. Each run picks one at random and keeps it to the end.

<img src="docs/screenshots/animations.svg" width="100%" alt="The ten animations: breach protocol, daemon upload, cyberdeck boot, ICE wall, Relic glitch, katana slash, quickhack ring, gig accepted, overheat meter and Blackwall">

## What you get

### In the desktop app

It ships as a Claude Code mod and shows in the app's Code tab.

- **[The moving city](#the-background-a-city-that-keeps-your-hours)** behind the chat. The bright parts sit at the sides, so the middle stays calm behind your words
- **[The ten animations](#the-animations-a-new-one-for-each-run)** in the running line
- **CyberClaude colors** on the whole session: near-black surfaces, cyan accents, and red, green and yellow where they mean something
- **Cut-corner message boxes** for your prompts and Claude's replies, and small dark tags for tool calls
- **Sounds**: rain, a low hum and short blips, silent until you press the speaker in the session's title bar

It's dark only.

**No city on Windows?** Turn on Settings > Personalization > Colors > Transparency effects, then quit Claude fully (tray icon too) and reopen it. With that setting off, the app hides the city.

### In the app and the terminal

- **Street cred**: every reply that used tools is a gig that pays eddies and cred, with extra for passing tests and commits. Levels run from Street Kid to Night City Legend; `/cred` shows yours
- **Black ICE**: a question before a command that destroys work for good, like `git reset --hard`, a force push or a recursive delete, in auto mode too. It's a reminder that matches common commands, not a security barrier, and it stays out of runs where nobody can answer, like `claude -p`
- 69 Night City words for when Claude is working
- Pop-ups when a limit passes 90%, and small jokes after `/compact` and `/clear`
- `/cyber` lists every piece and whether it's on

### In the terminal

The same mod dresses up Claude Code in a terminal:

- A pixel-art start screen: Claude in his jacket, a big title sized to your window, and a random line that knows what time it is ("It's 03:12. Night City's finest hour. Go to sleep, choom.")
- A working line with a small scanner animation, a running clock and a token count
- "Chromed it in 8s" after each reply instead of the usual done message
- Code blocks with a red side bar and a language tag
- A red/cyan bar showing the folder and whether Claude is working or ready

![Claude Code start screen in the terminal](docs/screenshots/claude-start.png)

The [full setup](#the-terminal-too) also dresses up the terminal itself:

- Two meters under Claude's prompt: how full the context is, and your 5-hour and weekly limits, each with its reset time
- A one-line welcome when you open a window (also time-aware: Friday afternoons get their own lines)
- A two-line prompt (Starship), colored `ls` with icons (lsd), and `cat` with syntax colors (bat)
- When a command fails you get a sarcastic line. For typos, it says "command not found" and suggests what you probably meant
- Ghost suggestions from your history and live colors while you type
- Tab titles, a folder badge, and the tab turns red while something long is running
- A quiet ping when a long command finishes while you're in another app
- A line when you quit Claude telling you how long you were jacked in
- An iTerm profile with the colors, and three faint background designs to pick from
- Three color palettes: `neon` (default), `soft` for bright rooms and long sessions, `contrast` on pure black
- Or kitty: the same colors and font, split panes, tab cards down the left side with git branch and Claude status (or one compact line each), shortcuts for tabs and prompts, a keyboard link picker and a drop-down terminal (see [kitty](#the-terminal-on-a-mac-kitty))
- `cyber rain`: digital-rain screensaver, any key stops it

![The terminal](docs/screenshots/shell.png)

## Install

### The desktop app

You need the `claude` command ([Claude Code](https://claude.com/claude-code)) for this step. In any terminal:

```sh
claude plugin marketplace add SafekOmmo/CyberClaude-2077
claude plugin install cyberclaude@cyberclaude
```

Then quit the Claude app completely (on Windows, from the tray icon too) and reopen it. Open a session in the Code tab and you're in Night City.

To switch pieces off, put lines like these in `~/.config/cyberclaude/settings.conf` (make the file if it isn't there) and restart the app:

```
claude.scene = off     # no city, keep the colors
claude.living = off    # the city stays at midnight
claude.workline = off  # no animation in the running line
claude.frames = off    # no message boxes
claude.cred = off      # no street cred
claude.ice = off       # no Black ICE questions
sound = off            # no sounds
claude.desktop = off   # the app's own look back
```

To remove it: `claude plugin uninstall cyberclaude@cyberclaude`.

### The terminal too

This sets up everything: the same mod, the terminal theme, and the `cyber` command that flips all these switches for you. Use it instead of the two commands above, not as well: it adds the mod itself.

On Windows, go to [The terminal on Windows](#the-terminal-on-windows). On a Mac you need [iTerm2](https://iterm2.com) or [kitty](https://sw.kovidgoyal.net/kitty/) (or both) and zsh (the default shell). Claude Code is optional: without it you just get the terminal half.

```sh
git clone https://github.com/SafekOmmo/CyberClaude-2077 ~/.cyberclaude
~/.cyberclaude/install.sh
```

The installer checks what you have and asks before it installs anything. If you have [Homebrew](https://brew.sh), it can fetch the tools (starship, lsd, bat, fzf, jq) and the JetBrains Mono Nerd Font for you. No Homebrew, or Homebrew choking on an older Intel Mac (mine did)? It offers to download ready-made copies straight from each tool's GitHub releases instead, checks each file against the checksum GitHub lists for it, and puts them in `~/.local/bin`. `cyber fetch` does the same thing any time later. Then open a new iTerm or kitty tab.

The first Claude session after installing shows three lines on where the switches are. You won't see them again.

It changes nothing it doesn't tell you about. Your `~/.zshrc` gets one marked block at the end, `~/.gitconfig` gets one include line, `~/.config/kitty/kitty.conf` (if you use kitty) gets one marked block at the end, and copies of all three are kept in `~/.config/cyberclaude/before/` first.

To get the full look in iTerm, pick the **CyberClaude** profile (Settings → Profiles → CyberClaude → Other Actions → Set as Default). The installer can do that for you; it waits until you quit iTerm, because iTerm overwrites its settings on the way out.

## The terminal on Windows

Works in PowerShell (5.1, which comes with Windows, and 7), in two terminals:

![CyberClaude in WezTerm on Windows](docs/screenshots/windows.png)

- **[WezTerm](https://wezterm.org)** is the one to get. It's the closest to the kitty setup below: split panes, tabs with the git branch that turn red while something runs, a keyboard link picker, and new settings show up at once. `winget install wez.wezterm` (the nightly build works too, but winget often refuses it because its checksum is out of date).
- **Windows Terminal**, which Windows 11 already has. You get a CyberClaude profile with the same colors, background and prompt. A long command shows a progress ring on the tab instead of a red tab.

You need [Python](https://www.python.org) 3.11 or newer (`winget install Python.Python.3.13`). Then, in PowerShell:

```powershell
git clone https://github.com/SafekOmmo/CyberClaude-2077 "$HOME\.cyberclaude"
powershell -ExecutionPolicy Bypass -File "$HOME\.cyberclaude\install.ps1"
```

It asks before it downloads anything or changes a default, and needs no admin rights (installing WezTerm may ask). It adds one marked block to your PowerShell profile, a Windows Terminal profile (as a separate file, so your own settings stay as they are unless you make it the default), and a `~\.wezterm.lua` if you have none. If you have your own WezTerm config, it prints the one line to add. `cyber`, its settings and `cyber uninstall` work as described below.

| Keys in WezTerm | What it does |
|---|---|
| Ctrl+Shift+D / Ctrl+Shift+Alt+D | split side by side / top and bottom |
| Alt+arrows, Ctrl+Alt+left / right | move between splits, resize |
| Ctrl+Shift+Enter | zoom one split, press again to go back |
| Ctrl+Shift+T, Alt+1 … 9 | new tab in the same folder, jump to a tab |
| Ctrl+Shift+I | rename the tab |
| Ctrl+Shift+PageUp / PageDown | move the tab along the bar |
| Ctrl+Shift+Up / Down | previous / next prompt |
| Ctrl+Shift+E | letters on every link on screen, type one to open it |
| Ctrl+Shift+L | the same for errors like `file.py:42`, opened in VS Code |
| Ctrl+Alt+E / Ctrl+Alt+H | the same for file paths / git hashes, copied |
| Ctrl+C / Ctrl+V | copy when something is selected (otherwise stop the command), paste |
| Shift+Enter | a new line in Claude's prompt |

What's different from the Mac:

- Only here so far: `cyber set rain.idle 5` starts the digital rain by itself after 5 minutes at an empty prompt. Any key stops it, `cyber set rain.idle off` turns it off (the default). It waits while you're in another app, and doesn't run in Claude's own tabs.
- `ls` and `cat` are colorful when you type them on their own. In a pipe, a script or with PowerShell options (`ls -Recurse`) they stay the normal PowerShell commands.
- PowerShell's own red error stays; the CyberClaude line and "did you mean" come under it.
- Ghost suggestions need PSReadLine 2.1 or newer; the installer offers the update on 5.1. Unknown commands don't turn red while you type.
- When you're in another app, "job done" is a notification in WezTerm and a flash on the taskbar in Windows Terminal.
- Not there: the tab bar on the left, tab cards, session tools, the folder badge and `quiet.focus`. For a drop-down terminal, Windows Terminal has its own: Win+`.

## The terminal on a Mac: kitty

If kitty is installed, the installer adds one block to the end of `~/.config/kitty/kitty.conf` that includes `kitty/cyberclaude.conf`. It gives you the same colors and font as the iTerm profile (no ligatures, no transparency, no blur: they made scrolling choppy), the welcome line, the tab titles, the quiet "job done" ping and the jack-in blip, and the tab that turns red while a long command runs. Because the block comes last, it wins over anything above it in your config. Remove it with `cyber uninstall`.

| Keys | What it does |
|---|---|
| Cmd+D / Cmd+Shift+D | split the window side by side / top and bottom (same folder) |
| Cmd+Option+arrows | move between splits |
| Cmd+Ctrl+left / right | make the split narrower / wider |
| Cmd+Shift+Enter | zoom one split, press again to go back |
| Cmd+T | new tab in the same folder |
| Cmd+1 … 9, Cmd+Shift+[ and ] | jump to a tab, previous / next tab (kitty's own) |
| Cmd+Shift+I | rename the tab |
| Cmd+Shift+left / right | move the tab along the bar |
| Cmd+Up / Down | jump to the previous / next prompt |
| Cmd+Shift+O | last command's output in a pager (`q` leaves) |
| Cmd+E | put letters on every link on screen, type one to open it |
| Cmd+Shift+L | pick an error like `file.py:42` on screen and open it at that line in VS Code (change the editor in `kitty/cyberclaude.conf`) |
| Cmd+Shift+E / Cmd+Option+E | the same for file paths / git hashes, copied to the clipboard |

The faint line-art background works in kitty too, at half the strength it has in iTerm, and only behind the terminal text (the tab bar stays solid). It follows the same switch: `cyber set backdrop a|b|c|off`. Off if scrolling ever feels heavy. Option works as Alt, so Option+arrow jumps words like it does in iTerm. `icat photo.png` shows a picture right in the terminal.

**Tabs.** The tab bar sits down the left side (kitty 0.48 and later), about 22 letters wide, and each tab is a small dark card with faint diagonal lines in its empty part; the open one is a little redder, with cyan text. Long names wrap onto more lines, lined up under the first letter of the name. Each card shows:

```
 1 HolonGTA · npm             yellow number, then the name
   overnight                  the git branch of the folder that tab is in
   ◆ needs you                what Claude is doing, if a Claude is running in that tab
```

Names are kept short: a shell tab shows the folder and the program without its options (`HolonGTA · npm run dev` becomes `HolonGTA · npm`), and a title Claude sets is cut to its first few words without filler (`Fix the login bug in auth module` becomes `Fix login bug`). A name you type yourself (Cmd+Shift+I) is shown as you wrote it.

The status line appears when a Claude Code session in the tab reports it (kitty 0.51 and Claude Code 2.1.295 or later): `● working` (gently pulses through shades of cyan), `◆ needs you` (a question or permission prompt is waiting), `✘ error`. When Claude finishes while you're in another tab, a bright cyan `✔` appears after the tab's name; it clears once you look. No Claude, no status line. The whole card turns dark red while Claude is working (`cyber off tabcolor` stops that, `cyber off pulse` keeps the word still). `cyber set tabstyle compact` swaps the cards for one short line per tab. `cyber set tabbar bottom` puts the bar back along the bottom as one slanted line per tab (`left` returns it). The tab titles come from `kitty/tab_bar.py`, which only reads the tab's folder, `.git/HEAD` and the status kitty already keeps; if you have your own `~/.config/kitty/tab_bar.py` the installer leaves it alone and tabs show plain names.

`cyber set backdrop` and `cyber set tabbar` reload kitty by themselves when the session tools are on (they need kitty's socket), and `cyber reload` does it on demand. Without them, press Ctrl+Cmd+, in kitty.

**Coming back.** After you log out, restart or shut down, kitty reopens with the same windows, tabs, splits, folders and scrollback (programs other than the shell aren't restarted). A plain Cmd+Q doesn't count: save a layout with Cmd+Option+Shift+S (session tools) and bring it back with Cmd+Option+S. kitty keeps the saved state encrypted, with the key in your login keychain; any program running as you can still read it, as it can your shell history.

The red tab uses kitty's remote control, locked down (with the session tools below on, it goes over their socket instead): `kitty/cyberclaude-tabcolor.conf` sets a password that is allowed to do exactly one thing, change a tab's color. It can't read your screen, type for you or run anything. The password is in the file because it protects nothing but the tab color. If your own `kitty.conf` already sets `allow_remote_control` or `remote_control_password`, the installer leaves that file out so your choice stands; the tab then just doesn't turn red.

### Sessions and tabs (optional)

A session is a saved set of tabs, splits and folders. These tools are opt-in because they switch kitty's remote control to a socket, so read this part first. Turn them on with `./install.sh --kitty-sessions` and off again with `./install.sh --no-kitty-sessions`.

What it changes (`kitty/cyberclaude-sessions.conf`): `allow_remote_control socket-only` and a socket at `/tmp/kitty-socket-<pid>`. That is the safer of the two remote-control modes: escape codes printed in a window (say, from a hostile file you `cat`) can't drive kitty, only the socket can. The tradeoff: any program running as you can read and type into your kitty windows through that socket. Other users on the Mac can't connect to it.

| Keys | What it does |
|---|---|
| Cmd+Option+S | pick a saved session (kitty's own session picker) |
| Cmd+Option+- | jump back to the previous session |
| Cmd+Option+Shift+S | save the tabs and splits you have now into `~/.config/kitty/sessions` |
| Cmd+Shift+P | [kesh](https://github.com/alienxp03/kesh): a keyboard picker for projects, sessions, tabs and windows (`cyber fetch kesh`) |
| Cmd+P | kesh: back to the previous session |

Two more tools work alongside, neither needs the socket from this repo:

- [kitty-session](https://github.com/mad01/kitty-session) (`ks`) runs its own kitty window where every Claude Code session is a tab, with a sidebar showing which are working, waiting for you or done. It has no prebuilt download, so build it with Go: `git clone https://github.com/mad01/kitty-session && cd kitty-session && go build -o ~/.local/bin/ks ./cmd/ks`, then put your project folders in `~/.config/ks/config.yaml` (`dirs:` list) and run `ks`.
- The [Raycast Kitty extension](https://www.raycast.com/jerome_soyer/kitty) searches and focuses kitty tabs from Raycast. Install Raycast, then the extension from its Store. It finds the socket above by itself.

Restart kitty after turning the session tools on, because the socket is only made when kitty starts.

**Drop-down terminal.** `kitten quick-access-terminal` slides a terminal down from the top of the screen and hides it again when you run it a second time. The installer links its settings; the hotkey is one step only you can do, because macOS owns global shortcuts: run `kitten quick-access-terminal` once, then System Settings → Keyboard → Keyboard Shortcuts → Services → General → "Quick access to kitty" and give it a key.

**Yazi (optional).** `cyber fetch yazi` downloads the [Yazi](https://yazi-rs.github.io) file browser (checksum-checked like the other tools). Type `y` to open it; when you quit, your shell is in the folder you browsed to. It shows image and file previews in kitty, and it wears the CyberClaude colors unless you have your own `~/.config/yazi`.

## Settings

Type `cyber`. You get a numbered list of everything; type the numbers you want to flip and press Enter. At the bottom are four presets, type the name to use one:

- **minimal**: keeps the colors, the prompt and the start screen, drops the jokes and sounds
- **quiet**: no sounds, pings or pop-ups; everything else stays as it is
- **calm**: fewer moving effects (no start-screen glitch, tab pulse, scanner line or moving city)
- **full**: everything on

![The cyber settings menu](docs/screenshots/cyber.png)

Or straight from the command line:

```sh
cyber off sound            # no blips
cyber off glitch tips      # "claude." is optional when the name is unique
cyber set backdrop c       # background design a, b, c, or off
cyber set alert.after 60   # only ping for commands longer than a minute
cyber preset minimal       # or quiet, calm (fewer moving effects), or full
cyber set palette soft     # terminal colors: neon (default), soft, contrast
cyber set quiet.hours 23-08  # no sounds or pings at night
cyber status               # everything and whether it's on
cyber doctor               # check what's installed and wired up
cyber fetch                # download missing tools without Homebrew
cyber reset                # back to the defaults
```

Settings live in `~/.config/cyberclaude/settings.conf`, which is plain text if you prefer editing by hand. Terminal changes show up in a new tab, Claude changes in the next Claude session.

### Quiet hours and quiet folders

`cyber set quiet.hours 23-08` keeps it silent overnight: no blips, no pings. It also goes quiet while a Mac Focus mode is on, if macOS lets it see that (it only does when iTerm has Full Disk Access; `cyber off quiet.focus` stops it looking).

For work projects or screen shares, drop an empty `.cyberquiet` file in a folder:

```sh
touch .cyberquiet
```

In that folder and everything under it, the jokes are off (error lines, spinner words, done lines, tips, the start-screen line). The colors stay.

### Your own lines

```sh
cyber lines                                       # what kinds there are, and how many
cyber lines add welcome "Coffee first, then prod."
cyber lines add error "Skill issue, choom."
cyber lines show welcome                          # all of them, yours marked +
cyber lines remove welcome 25
```

Kinds: welcome, spinner, done, hint, tip, error, notfound, jackout, compact, clear, and the time-aware ones (late, early, monday, friday, weekend). `{time}` in a jackout or late line becomes the time. Yours are kept in `~/.config/cyberclaude/lines.json`, so updates never touch them. The built-in ones are in `claude/plugin/cyberclaude/hooks/lines.ts` if you want to read them all.

## Updating and removing

```sh
cyber update      # git pull + re-apply
cyber version     # which one you have
cyber uninstall   # takes everything back out
```

Once a day, in the background, the terminal checks this repo's `VERSION` file. When there's a newer one, the welcome line says so with the command to update. That's one small request to GitHub and nothing is sent; `cyber off update.check` turns it off.

Uninstall removes the zshrc block, the git include, the kitty block, the iTerm profile, and the Claude mod, theme and status line. If you had your own status line or theme before, it puts those back. Your own lines stay in `~/.config/cyberclaude/lines.json` in case you come back. Tools installed through Homebrew stay (`brew uninstall` them if you want), and so do ones `cyber fetch` downloaded (they're in `~/.local/bin`).

## What's in here

```
claude/plugin/             the mod: the desktop app's look and Claude Code's (TypeScript, with tests)
art/                       pixel art, and the desktop app's city (make_scene.py) and this page's moving pictures (make_showcase.mjs)
install.sh, uninstall.sh   setup and removal
install.ps1, uninstall.ps1 the same for Windows
windows/                   PowerShell side, the WezTerm setup, and the Windows Terminal profile maker
bin/cyber                  the settings command
tools/fetch.py             downloads the tools without Homebrew (cyber fetch)
shell/                     zsh side: init, welcome line, error lines, did-you-mean, rain, update check
prompt/starship.toml       the prompt
extras/                    colors for lsd, bat, git and Yazi
iterm/                     the iTerm profile, background designs and their generator
kitty/                     the kitty settings (colors, tabs, splits, shortcuts) and the drop-down terminal
claude/statusline.sh       the meters under the Claude prompt (statusline.py on Windows)
claude/theme.json          the Claude Code color theme
sounds/                    the two tiny sound effects
```

Everything except the mod is plain zsh, bash, PowerShell, Lua or Python with no extra packages. The mod has tests: `cd claude/plugin/cyberclaude && claude plugin test .`

## Notes

- The desktop look is new in 1.7.0 and was tested on Windows 11. It hasn't been tested on a Mac yet.
- The terminal part was built and used on an Intel Mac with macOS 15, iTerm2 and kitty 0.51. Apple Silicon should be fine. The Windows version is new in 1.6.0, tested on Windows 11. Linux and other terminals aren't tested; the Claude mod and most shell bits might work, the iTerm and kitty parts won't. In kitty there is no folder badge and no background line art (those are iTerm features).
- The mod needs a recent Claude app, or a recent Claude Code with mod support. If `claude plugin` doesn't exist on yours, run `claude update`.
- The pixel art and all the lines are original. No game assets, logos or fonts are used.

This is an unofficial fan project. It isn't affiliated with or endorsed by CD PROJEKT RED or Anthropic. Cyberpunk 2077 is a trademark of CD PROJEKT S.A.

MIT license, see [LICENSE](LICENSE).
