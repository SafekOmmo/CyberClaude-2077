#!/usr/bin/env python3
"""Write the Windows Terminal profile and the WezTerm colors from the palette the Mac profiles use.

  py -3 make_windows.py     (install.ps1 and `cyber set palette|backdrop|tabbar` run it)

Makes, from ~/.config/cyberclaude/settings.conf:
  windows/generated/cyberclaude.lua    colors and settings, read by windows/wezterm.lua
  windows/generated/*.wav              the two sounds at a quarter volume (Windows can't play them quieter)
  %LOCALAPPDATA%/Microsoft/Windows Terminal/Fragments/CyberClaude/cyberclaude.json
                                       a "CyberClaude" profile; your own settings.json isn't touched
"""
import importlib.util
import json
import os
import shutil
import struct
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "generated")
GUID = "{c7b2e077-2077-4c0d-9e77-0c1b2e077001}"
FONT = "JetBrainsMono Nerd Font Mono"
FRAGMENT = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows Terminal", "Fragments",
                        "CyberClaude", "cyberclaude.json")

spec = importlib.util.spec_from_file_location("make_theme", os.path.join(ROOT, "iterm", "make_theme.py"))
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)
C = theme.COLORS
ANSI = [C["Ansi %d Color" % i] for i in range(16)]


def settings():
    conf = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "cyberclaude", "settings.conf")
    out = {}
    try:
        with open(conf, encoding="utf-8") as f:
            for raw in f:
                line = raw.split("#", 1)[0]
                if "=" in line:
                    k, v = (p.strip() for p in line.split("=", 1))
                    out[k] = v
    except OSError:
        pass
    return out


def has_font():
    folders = [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
               os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")]
    return any(f.lower().startswith("jetbrainsmononerdfontmono-regular")
               for d in folders if os.path.isdir(d) for f in os.listdir(d))


def lua(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return "{ %s }" % ", ".join(lua(v) for v in value)
    if isinstance(value, dict):
        return "{\n%s}" % "".join("  %s = %s,\n" % (k, lua(v)) for k, v in value.items())
    return json.dumps(value)  # colors and plain words only: same quoting in Lua


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def quiet_copy(name, volume):
    dest = os.path.join(OUT, name)
    with wave.open(os.path.join(ROOT, "sounds", name)) as w:
        params, data = w.getparams(), w.readframes(w.getnframes())
    if params.sampwidth != 2:
        shutil.copyfile(os.path.join(ROOT, "sounds", name), dest)
        return
    samples = struct.unpack("<%dh" % (len(data) // 2), data)
    with wave.open(dest, "wb") as w:
        w.setparams(params)
        w.writeframes(struct.pack("<%dh" % len(samples), *(int(s * volume) for s in samples)))


def main():
    s = settings()
    backdrop = s.get("backdrop", "b")
    backdrop = backdrop if backdrop in ("a", "b", "c") else "off"
    pwsh = shutil.which("pwsh")
    shell = "pwsh.exe" if pwsh else "powershell.exe"
    font = has_font()

    write(os.path.join(OUT, "cyberclaude.lua"),
          "-- Made by windows/make_windows.py from your settings. Don't edit by hand: use `cyber`.\nreturn " + lua({
              "background": C["Background Color"], "foreground": C["Foreground Color"],
              "cursor_bg": C["Cursor Color"], "cursor_fg": C["Cursor Text Color"],
              "selection_bg": C["Selection Color"], "selection_fg": C["Selected Text Color"],
              "ansi": ANSI[:8], "brights": ANSI[8:],
              "backdrop": backdrop, "tabbar": "bottom" if s.get("tabbar") == "bottom" else "top",
              "tabcolor": s.get("tabcolor") != "off", "shell": shell,
          }) + "\n")
    quiet_copy("done.wav", 0.25)
    quiet_copy("jackin.wav", 0.2)
    print("wrote the WezTerm colors")

    if not (shutil.which("wt") or os.path.isdir(os.path.dirname(os.path.dirname(FRAGMENT)))):
        return
    names = ["black", "red", "green", "yellow", "blue", "purple", "cyan", "white"]
    scheme = {"name": "CyberClaude", "background": C["Background Color"], "foreground": C["Foreground Color"],
              "cursorColor": C["Cursor Color"], "selectionBackground": C["Selection Color"]}
    for i, n in enumerate(names):
        scheme[n], scheme["bright" + n.capitalize()] = ANSI[i], ANSI[i + 8]
    profile = {
        "guid": GUID, "name": "CyberClaude",
        "commandline": shell + " -NoLogo",
        "startingDirectory": "%USERPROFILE%",
        "colorScheme": "CyberClaude",
        "font": {"face": FONT if font else "Cascadia Mono", "size": 11},
        "cursorShape": "filledBox", "padding": "10, 6, 10, 6",
        "bellStyle": "taskbar",   # the "job done" ping: a flash on the taskbar, no beep
        "tabColor": "#42101E",
    }
    if backdrop != "off":
        profile.update({"backgroundImage": os.path.join(ROOT, "iterm", "backdrop-%s.png" % backdrop),
                        "backgroundImageStretchMode": "fill", "backgroundImageOpacity": 0.3})
    write(FRAGMENT, json.dumps({"profiles": [profile], "schemes": [scheme]}, indent=2) + "\n")
    print("wrote the Windows Terminal profile")


if __name__ == "__main__":
    main()
