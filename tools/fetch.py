#!/usr/bin/env python3
"""Download CyberClaude's tools without Homebrew or winget (Intel and Apple Silicon Macs, Windows).

  cyber fetch               the missing ones of: starship lsd bat fzf jq
  cyber fetch bat fzf       just these (also when they're already installed: an upgrade)
  cyber fetch font          the JetBrains Mono Nerd Font (the prompt's icons)
  cyber fetch yazi          optional: the Yazi file browser (type y to open it; never fetched by default)
  cyber fetch kesh          optional: the kesh session/tab picker for kitty (see README, "Sessions and tabs")

Each tool comes from its own project's latest GitHub release, ready-made for this computer.
The download is checked against the SHA-256 that GitHub lists for that file, and nothing
is installed when it doesn't match. Tools go to ~/.local/bin, the font to ~/Library/Fonts
(on Windows: your own fonts folder, no admin rights needed).
"""
import hashlib
import io
import json
import os
import platform
import re
import shutil
import ssl
import subprocess
import sys
import tarfile
import urllib.error
import urllib.request
import zipfile

BIN = os.path.normpath(os.path.expanduser("~/.local/bin"))
WINDOWS = os.name == "nt"
FONTS = (os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts") if WINDOWS
         else os.path.expanduser("~/Library/Fonts"))
INTEL = platform.machine().lower() in ("x86_64", "amd64")
A64 = "x86_64" if INTEL else "aarch64"
GO = "amd64" if INTEL else "arm64"

# tool -> (GitHub repo, the release file for this Mac)
TOOLS = {
    "starship": ("starship/starship", r"starship-%s-apple-darwin\.tar\.gz" % A64),
    "lsd": ("lsd-rs/lsd", r"lsd-v[\d.]+-%s-apple-darwin\.tar\.gz" % A64),
    "bat": ("sharkdp/bat", r"bat-v[\d.]+-%s-apple-darwin\.tar\.gz" % A64),
    "fzf": ("junegunn/fzf", r"fzf-[\d.]+-darwin_%s\.tar\.gz" % GO),
    "jq": ("jqlang/jq", r"jq-macos-%s" % GO),
    "yazi": ("sxyazi/yazi", r"yazi-%s-apple-darwin\.zip" % A64),
    "kesh": ("alienxp03/kesh", r"kesh_[\d.]+_darwin_%s\.tar\.gz" % GO),
}
if WINDOWS:  # jq and kesh aren't needed there (the status line is Python, kesh is for kitty)
    TOOLS = {
        "starship": ("starship/starship", r"starship-%s-pc-windows-msvc\.zip" % A64),
        "lsd": ("lsd-rs/lsd", r"lsd-v[\d.]+-%s-pc-windows-msvc\.zip" % A64),
        "bat": ("sharkdp/bat", r"bat-v[\d.]+-%s-pc-windows-msvc\.zip" % A64),
        "fzf": ("junegunn/fzf", r"fzf-[\d.]+-windows_%s\.zip" % GO),
        "yazi": ("sxyazi/yazi", r"yazi-%s-pc-windows-msvc\.zip" % A64),
    }
OPTIONAL = {"yazi", "kesh"}  # only fetched when you name them
FONT = ("ryanoasis/nerd-fonts", r"JetBrainsMono\.zip")
FONT_FILES = re.compile(r"JetBrainsMonoNerdFontMono-[A-Za-z]+\.ttf")  # the Mono set (what the profile uses)

CYAN, RED, GREY, DIM, R = "\x1b[38;2;85;234;212m", "\x1b[38;2;197;0;60m", "\x1b[38;2;122;127;144m", "\x1b[38;2;74;78;92m", "\x1b[0m"
if not sys.stdout.isatty():
    CYAN = RED = GREY = DIM = R = ""


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cyberclaude-fetch", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.URLError as err:
        # Python can miss a certificate that Windows itself knows or fetches when needed. Windows' own curl
        # checks the certificate too, with Windows' list.
        curl = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe")
        if not (WINDOWS and isinstance(err.reason, ssl.SSLError) and os.path.exists(curl)):
            raise
        r = subprocess.run([curl, "-fsSL", "--proto", "=https", "--proto-redir", "=https", "--max-time", "120",
                            "-A", "cyberclaude-fetch", url], capture_output=True)
        if r.returncode:
            raise RuntimeError("download failed: %s" % r.stderr.decode("utf-8", "replace").strip())
        return r.stdout


def release_file(repo, pattern):
    """(name, tag, bytes) of the latest release's file matching pattern, checked against GitHub's digest."""
    rel = json.loads(get("https://api.github.com/repos/%s/releases/latest" % repo))
    for asset in rel.get("assets", []):
        if re.fullmatch(pattern, asset.get("name", "")):
            digest = asset.get("digest") or ""
            if not digest.startswith("sha256:"):
                raise RuntimeError("GitHub lists no checksum for %s, so it isn't installed" % asset["name"])
            url = asset["browser_download_url"]
            if not url.startswith("https://github.com/%s/releases/download/" % repo):
                raise RuntimeError("unexpected download address for %s" % asset["name"])
            data = get(url)
            if hashlib.sha256(data).hexdigest() != digest[7:]:
                raise RuntimeError("%s didn't match its checksum, so it isn't installed" % asset["name"])
            return asset["name"], rel.get("tag_name", ""), data
    raise RuntimeError("no ready-made file for this computer in %s's latest release" % repo)


def install_binary(tool, name, data):
    if WINDOWS:
        tool += ".exe"
    if name.endswith(".tar.gz"):
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            member = next((m for m in tar.getmembers() if m.isfile() and os.path.basename(m.name) == tool), None)
            if member is None:
                raise RuntimeError("%s isn't inside %s" % (tool, name))
            data = tar.extractfile(member).read()
    elif name.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            member = next((i for i in z.infolist() if not i.is_dir() and os.path.basename(i.filename) == tool), None)
            if member is None:
                raise RuntimeError("%s isn't inside %s" % (tool, name))
            data = z.read(member)
    os.makedirs(BIN, exist_ok=True)
    dest = os.path.join(BIN, tool)
    tmp = dest + ".cyber-tmp"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.chmod(tmp, 0o755)
    os.replace(tmp, dest)
    return dest


def fetch_tool(tool):
    repo, pattern = TOOLS[tool]
    name, tag, data = release_file(repo, pattern)
    dest = install_binary(tool, name, data)
    print("  %s✓%s %s %s%s → %s%s" % (CYAN, R, tool, DIM, tag, dest.replace(os.path.expanduser("~"), "~"), R))


def register_font(path):
    """Windows only sees a font in your own fonts folder once it's listed in your registry."""
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts") as key:
        name = os.path.splitext(os.path.basename(path))[0]
        winreg.SetValueEx(key, "%s (TrueType)" % name, 0, winreg.REG_SZ, path)


def fetch_font():
    name, tag, data = release_file(*FONT)
    os.makedirs(FONTS, exist_ok=True)
    count = 0
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            base = os.path.basename(info.filename)
            if FONT_FILES.fullmatch(base):  # plain file names only: nothing lands outside ~/Library/Fonts
                with open(os.path.join(FONTS, base), "wb") as fh:
                    fh.write(z.read(info))
                if WINDOWS:
                    register_font(os.path.join(FONTS, base))
                count += 1
    if not count:
        raise RuntimeError("no JetBrains Mono Nerd Font files in %s" % name)
    print("  %s✓%s JetBrains Mono Nerd Font %s%s, %d files → %s%s" % (CYAN, R, DIM, tag, count, FONTS.replace(os.path.expanduser("~"), "~"), R))
    print("    %srestart your terminal to use it%s" % (DIM, R))


def main(args):
    if args and args[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    if platform.system() not in ("Darwin", "Windows"):
        print("%sThese downloads are the macOS and Windows builds; on other systems use your package manager.%s" % (RED, R))
        return 1
    wanted = args or [t for t in TOOLS if t not in OPTIONAL and not shutil.which(t)]
    if wanted == ["all"]:
        wanted = [t for t in TOOLS if t not in OPTIONAL] + ["font"]
    unknown = [w for w in wanted if w not in TOOLS and w != "font"]
    if unknown:
        print("%sUnknown: %s.%s It fetches: %s, font" % (RED, ", ".join(unknown), R, ", ".join(TOOLS)))
        return 1
    if not wanted:
        print("%sAll tools are already here. (cyber fetch <name> to upgrade one, cyber fetch font for the font)%s" % (GREY, R))
        return 0
    print("%s▚ Downloading%s %s%s (%s)%s" % (CYAN, R, GREY, " ".join(wanted),
          "Windows" if WINDOWS else "Intel Mac" if INTEL else "Apple Silicon Mac", R))
    failed = 0
    for w in wanted:
        try:
            fetch_font() if w == "font" else fetch_tool(w)
        except Exception as err:  # one tool failing shouldn't stop the others
            failed += 1
            print("  %s✘%s %s: %s" % (RED, R, w, err))
    if any(w in TOOLS for w in wanted) and BIN not in [os.path.normpath(p) for p in os.environ.get("PATH", "").split(os.pathsep) if p]:
        print("  %s~/.local/bin isn't on your PATH in this window; new tabs have it (CyberClaude adds it).%s" % (DIM, R))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
