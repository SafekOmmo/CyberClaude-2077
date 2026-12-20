# CyberClaude 2077

A Night City skin for your Mac terminal and for Claude Code.

I spend most of my day in iTerm talking to Claude, and the stock look got old. So I dressed the whole thing up in Cyberpunk colors: deep reds, cyan, a bit of yellow, a pixel-art Claude in a jacket, and a pile of sarcastic one-liners. Then I kept going, and it turned into this.

Every piece can be switched off on its own, so you can keep the colors and drop the jokes, or the other way round.

![Claude Code start screen](docs/screenshots/claude-start.png)

## What you get

**In Claude Code** (it ships as a Claude Code mod):

- A pixel-art start screen: Claude in a street jacket, a big title sized to your window, and a random line that knows what time it is ("It's 03:12. Night City's finest hour. Go to sleep, choom.")
- A working line with a small scanner animation, a running clock and a token count, plus about 60 Night City spinner words
- "Chromed it in 8s" after each reply instead of the usual done message
- Code blocks with a red side bar and a language tag
- A red/cyan bar showing the folder and whether Claude is working or ready
- Two meters under the prompt: how full the context is, and your 5-hour and weekly limits, each with its reset time
- Pop-ups when a limit passes 90%, and small jokes after `/compact` and `/clear`
- A `/cyber` command that lists all of the above and what's on

![Claude working](docs/screenshots/claude-work-working.png)

![A finished reply](docs/screenshots/claude-work.png)

**In the terminal:**

- A one-line welcome when you open a window (also time-aware: Friday afternoons get their own lines)
- A two-line prompt (Starship), colored `ls` with icons (lsd), and `cat` with syntax colors (bat)
- When a command fails you get a sarcastic line. For typos, it says "command not found" and suggests what you probably meant
- Ghost suggestions from your history and live colors while you type
- Tab titles, a folder badge, and the tab turns red while something long is running
- A quiet ping when a long command finishes while you're in another app
- A line when you quit Claude telling you how long you were jacked in
- An iTerm profile with the colors, and three faint background designs to pick from
- `cyber rain`: digital-rain screensaver, any key stops it

![The terminal](docs/screenshots/shell.png)

## Install

You need a Mac with [iTerm2](https://iterm2.com) and zsh (the default shell). Claude Code is optional: without it you just get the terminal half.

```sh
git clone https://github.com/SafekOmmo/CyberClaude-2077 ~/.cyberclaude
~/.cyberclaude/install.sh
```

The installer checks what you have and asks before it installs anything. If you have [Homebrew](https://brew.sh), it can fetch the tools (starship, lsd, bat, fzf, jq) and the JetBrains Mono Nerd Font for you. Then open a new iTerm tab.

It changes nothing it doesn't tell you about. Your `~/.zshrc` gets one marked block at the end, `~/.gitconfig` gets one include line, and copies of both are kept in `~/.config/cyberclaude/before/` first.

To get the full look in iTerm, pick the **CyberClaude** profile (Settings → Profiles → CyberClaude → Other Actions → Set as Default). The installer can do that for you; it waits until you quit iTerm, because iTerm overwrites its settings on the way out.

## Settings

Type `cyber`. You get a numbered list of everything; type the numbers you want to flip and press Enter.

![The cyber settings menu](docs/screenshots/cyber.png)

Or straight from the command line:

```sh
cyber off sound            # no blips
cyber off glitch tips      # "claude." is optional when the name is unique
cyber set backdrop c       # background design a, b, c, or off
cyber set alert.after 60   # only ping for commands longer than a minute
cyber status               # everything and whether it's on
cyber doctor               # check what's installed and wired up
cyber lines                # edit every line of text it says
cyber reset                # back to the defaults
```

Settings live in `~/.config/cyberclaude/settings.conf`, which is plain text if you prefer editing by hand. Terminal changes show up in a new tab, Claude changes in the next Claude session.

All the lines (welcome lines, spinner words, done lines, tips, error jokes) are in one file, `claude/plugin/cyberclaude/hooks/lines.ts`. It's JSON with a header, so it's easy to add your own.

## Updating and removing

```sh
cyber update      # git pull + re-apply
cyber uninstall   # takes everything back out
```

Uninstall removes the zshrc block, the git include, the iTerm profile, and the Claude mod, theme and status line. If you had your own status line or theme before, it puts those back. Tools installed through Homebrew stay; remove them with `brew uninstall` if you want.

## What's in here

```
install.sh, uninstall.sh   setup and removal
bin/cyber                  the settings command
shell/                     zsh side: init, welcome line, error lines, did-you-mean, rain
prompt/starship.toml       the prompt
extras/                    colors for lsd, bat and git
iterm/                     the iTerm profile, background designs and their generator
claude/plugin/             the Claude Code mod (TypeScript, with tests)
claude/statusline.sh       the meters under the Claude prompt
claude/theme.json          the Claude Code color theme
art/                       pixel-art source for the start screen
sounds/                    the two tiny sound effects
```

Everything except the mod is plain zsh, bash or Python with no extra packages. The mod has tests: `cd claude/plugin/cyberclaude && claude plugin test .`

## Notes

- Built and used on an Intel Mac with macOS 15 and iTerm2. Apple Silicon should be fine. Linux and other terminals aren't tested; the Claude mod and most shell bits might work, the iTerm parts won't.
- The Claude part needs a recent Claude Code with mod support. If `claude plugin` doesn't exist on yours, run `claude update`.
- The pixel art and all the lines are original. No game assets, logos or fonts are used.

This is an unofficial fan project. It isn't affiliated with or endorsed by CD PROJEKT RED or Anthropic. Cyberpunk 2077 is a trademark of CD PROJEKT S.A.

MIT license, see [LICENSE](LICENSE).
