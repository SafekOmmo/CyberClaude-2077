# cyberclaude (Claude Code mod)

The Claude Code half of [CyberClaude](../../../README.md): a Night City skin for Claude Code.
It draws a pixel-art start screen with a time-aware line, Night City spinner words, a working
line with a scanner animation, a time and a token count, done lines, framed code blocks, a
folder and ready/working bar, limit warnings past 90%, and small jokes after `/compact` and `/clear`.

In the Claude desktop app it's a full theme: colors, a moving Night City behind the chat, cut-corner
message boxes and optional sounds (`hooks/desktop.tsx`; the city is drawn by `art/make_scene.py`).
`hooks/make-colors.js` is a copy of the one in Claude Code's plugin-authoring skill.

Finished gigs pay street cred and eddies (`hooks/cred.ts`, `/cred`). Black ICE asks you before commands
that destroy work (`hooks/shellcmd.ts`): a reminder, not a security barrier. On the desktop the city
follows the time of day and your test runs.

Type `/cyber` in Claude Code to see every part and whether it's on. Switch parts with the
`cyber` command in your shell (`cyber off claude.glitch`), or by editing
`~/.config/cyberclaude/settings.conf` (`claude.glitch = off`). Changes apply in the next session.

Install it with the repo's `install.sh`, or on its own:

    claude plugin marketplace add <path to the repo>/claude/plugin
    claude plugin install cyberclaude@cyberclaude

All text lives in `hooks/lines.ts`. Tests: `claude plugin test .`

Unofficial fan project, not affiliated with CD PROJEKT RED or Anthropic. MIT license.
