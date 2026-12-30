"""Social Downloader - download videos, Reels, audio and channels via yt-dlp.

Developed by Blessed Tanaka Saunyama
https://saunymabt.dev
"""

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from . import __author__, __version__, __website__

URLS_FILE = "urls.txt"
LIST_FILE = "listed.txt"
OUTPUT_DIR = "downloads"
COOKIES_DIR = "cookies"
COOKIES_FILE = "cookies.txt"
COOKIES_FROM_BROWSER = "chrome"
CONFIG_APP = "Social Downloader"
CONFIG_APP_LOWER = "social-downloader"
COOKIES_ENV = "SOCIAL_DL_COOKIES"
EDITOR_ENV = "SOCIAL_DL_EDITOR"
MIN_FREE_ENV = "SOCIAL_DL_MIN_FREE_GIB"
MIN_FREE_GIB = 5.0
QUALITY_ENV = "SOCIAL_DL_QUALITY"
DEFAULT_QUALITY = 720
SETTINGS_FILE = "settings.txt"
LIMIT_ENV = "SOCIAL_DL_LIMIT"
AFTER_ENV = "SOCIAL_DL_AFTER"
BROWSER_ENV = "SOCIAL_DL_BROWSER"
AUDIO_ENV = "SOCIAL_DL_AUDIO"
SITE_ENV = "SOCIAL_DL_SITE"
LIST_FILE_ENV = "SOCIAL_DL_LIST_FILE"
JS_RUNTIME_ENV = "SOCIAL_DL_JS_RUNTIME"
JS_RUNTIMES = ("deno", "node", "bun", "quickjs", "qjs")
URLS_ENV = "SOCIAL_DL_URLS"
OUT_MODE_ENV = "SOCIAL_DL_OUT_MODE"
OUT_MODE_DEFAULT = "default"
OUT_MODE_CURRENT = "current"
APP_DOWNLOADS_DIR = CONFIG_APP if os.name == "nt" else CONFIG_APP_LOWER

SETTINGS_TEMPLATE = f"""# =====================================================================
# Social Downloader - settings.txt
# Developed by Blessed Tanaka Saunyama (https://saunymabt.dev)
# =====================================================================
# HOW TO EDIT:
#   1. Open with: sd --settings  (Notepad / mousepad / kate / TextEdit)
#   2. Every option below is commented out (#) and uses its built-in default.
#      To change one, remove the '# ' at the start of the line, set a value, save.
#   3. Run sd. Changes apply immediately (no terminal restart needed).
#   4. Delete this file or run sd --reset-settings --yes to restore this template.
#   5. Individual commands (sd --set-quality 480, sd --set-out PATH, ...)
#      uncomment and update the matching line in this file automatically.
#   Paths use \\ on Windows and / on macOS/Linux. Quotes are optional.
#
# QUICK EXAMPLES (uncomment the lines you want):
#   {QUALITY_ENV}=480
#   {OUT_MODE_ENV}=current
#   SOCIAL_DL_DOWNLOADS=D:\\Videos
#   {COOKIES_ENV}=D:\\cookies.txt
# =====================================================================

# --- Folders and input ---
# Data folder: urls.txt, clean.txt, failed.txt, archive.txt, listed.txt, local cookies.txt / cookies/
# SOCIAL_DL_HOME=C:\\path\\to\\data-folder
# Download root mode: default (<user>/Videos/{APP_DOWNLOADS_DIR}) or current (folder where sd is run)
# {OUT_MODE_ENV}={OUT_MODE_DEFAULT}
# Custom downloads root (videos go in <root>/<site>/; -o / --out overrides for one run)
# SOCIAL_DL_DOWNLOADS=C:\\path\\to\\Videos
# Fixed urls.txt path (open with sd --urls; blank = local urls.txt or <data folder>/urls.txt)
# {URLS_ENV}=C:\\path\\to\\urls.txt

# --- Cookies and editor ---
# Exact cookies.txt path (blank = best match per site from local + protected default, then browser)
# {COOKIES_ENV}=C:\\path\\to\\cookies.txt
# Editor for sd --settings, sd --urls and sd --edit-cookies (notepad, mousepad, kate, nano, ...)
# {EDITOR_ENV}=notepad
# Browser cookies fallback: chrome, edge, firefox, brave, safari, none
# {BROWSER_ENV}={COOKIES_FROM_BROWSER}
# JS runtime for YouTube bot challenges: auto (deno/node/bun), deno, node, none
# {JS_RUNTIME_ENV}=auto

# --- Download behavior ---
# Max video height in pixels (default: {DEFAULT_QUALITY}; 'best' or 0 = no cap)
# {QUALITY_ENV}={DEFAULT_QUALITY}
# Low disk space warning threshold in GiB (default: {MIN_FREE_GIB:g}; 0 disables)
# {MIN_FREE_ENV}={MIN_FREE_GIB:g}
# Max items per channel/playlist (blank = unlimited)
# {LIMIT_ENV}=20
# Only items uploaded on/after YYYYMMDD (blank = all dates)
# {AFTER_ENV}=20260101
# Audio only as MP3 (true / false)
# {AUDIO_ENV}=false
# Force output subfolder name (blank = auto-detect from URL: youtube, facebook, x, ...)
# {SITE_ENV}=youtube
# File for sd --list results (blank = listed.txt in the data folder)
# {LIST_FILE_ENV}=channels.txt
"""

URLS_TEMPLATE = """# =====================================================================
# Social Downloader - urls.txt
# Developed by Blessed Tanaka Saunyama (https://saunymabt.dev)
# =====================================================================
# HOW TO EDIT:
#   1. Open with: sd --urls  (Notepad / mousepad / kate / TextEdit)
#   2. Paste links below (one per line, or messy text with many links).
#   3. Lines starting with # are ignored (comments and examples).
#   4. To use an example below, uncomment its line (remove the '# ' at the start).
#   5. Save the file, then run: sd
#   6. Plain sd always uses this file unless you pass links or a file,
#      e.g. sd https://... / sd my_links.txt / sd --urls-file PATH
#
# EXAMPLES (uncomment to use):
# https://www.facebook.com/reel/1234567890/
# https://www.youtube.com/watch?v=dQw4w9WgXcQ
# https://www.youtube.com/@SomeChannel/videos
# https://www.instagram.com/reel/ABC123/
# https://www.tiktok.com/@user/video/1234567890
# https://x.com/user/status/1234567890
# https://www.linkedin.com/posts/user-1234567890
#
# TIPS:
#   - Channels/playlists: limit items with sd --set-limit 20 or -l 20.
#   - Login-gated content: paste cookies with sd --edit-cookies.
#   - Facebook Reels collector: sd copy-collect (copies collect.js to clipboard).
#   - Deduplication, archive and failed links live in your data folder (sd --show-paths).
# =====================================================================
"""

COOKIE_TEMPLATE = (
    "# Netscape HTTP Cookie File\n"
    "# Social Downloader default cookies - paste your exported cookies below this line.\n"
    "# Open to edit: sd --edit-cookies   |   Show this path: sd --cookies-path\n"
    "# Cookie extension: https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc?hl=en\n"
)

# ID first so links map to filenames without network access
OUTPUT_TEMPLATE = "%(id)s_%(uploader).40s_%(title).70s.%(ext)s"

# Resolved at the start of main()
BASE = Path.cwd()
DEFAULT_COOKIE_FILE = Path.cwd() / COOKIES_FILE

SITE_NAMES = {
    "facebook.com": "facebook",
    "fb.com": "facebook",
    "fb.watch": "facebook",
    "instagram.com": "instagram",
    "tiktok.com": "tiktok",
    "vm.tiktok.com": "tiktok",
    "x.com": "x",
    "twitter.com": "x",
    "fxtwitter.com": "x",
    "youtube.com": "youtube",
    "youtu.be": "youtube",
    "m.youtube.com": "youtube",
    "threads.net": "threads",
    "vimeo.com": "vimeo",
    "reddit.com": "reddit",
    "pinterest.com": "pinterest",
    "twitch.tv": "twitch",
    "linkedin.com": "linkedin",
}

SITE_DOMAINS = {
    "facebook": ("facebook.com", "fb.com", "fb.watch"),
    "instagram": ("instagram.com",),
    "tiktok": ("tiktok.com",),
    "x": ("x.com", "twitter.com"),
    "youtube": ("youtube.com", "youtu.be", "google.com"),
    "threads": ("threads.net", "instagram.com"),
    "vimeo": ("vimeo.com",),
    "reddit": ("reddit.com",),
    "pinterest": ("pinterest.com",),
    "twitch": ("twitch.tv",),
    "linkedin": ("linkedin.com",),
}

# Cookie names that indicate an actual logged-in session for a site
AUTH_COOKIE_NAMES = frozenset({
    "SID", "HSID", "SSID", "APISID", "SAPISID", "LOGIN_INFO",
    "__Secure-1PSID", "__Secure-3PSID", "__Secure-1PAPISID", "__Secure-3PAPISID",
    "__Secure-1PSIDTS", "__Secure-3PSIDTS", "SIDCC", "__Secure-3PSIDCC",
    "c_user", "xs", "sb", "fr", "datr",
    "sessionid", "sessionid_web", "ds_user_id", "k_token",
    "ct0", "auth_token", "twid",
    "apsid", "li_at", "auth",
})

OFFLINE_MSG = (
    "No internet connection detected.\n"
    "  Reconnect to Wi-Fi / Ethernet and run again:  sd\n"
    "  Already-downloaded videos are skipped, so nothing is lost."
)


def clean_urls(text: str) -> list[str]:
    """Extract unique URLs from pasted text, keeping order; ignore # comment lines."""
    found = []
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            continue
        found.extend(re.findall(r"https?://[^\s\"'<>]+", line))
    seen = set()
    urls = []
    for raw in found:
        url = raw.strip().rstrip(",;)]}.\\")
        if url.startswith("http") and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def site_of(url: str) -> str:
    """Folder-safe platform name for a URL."""
    host = urllib.parse.urlparse(url).netloc.lower().split(":")[0]
    for part in (host, host.removeprefix("www."), host.removeprefix("m.")):
        if part in SITE_NAMES:
            return SITE_NAMES[part]
    cleaned = host.removeprefix("www.").removeprefix("m.")
    return re.sub(r"[^a-z0-9._-]", "", cleaned) or "other"


def is_online() -> bool:
    """Check connectivity without raising or printing."""
    for host in ("1.1.1.1", "8.8.8.8"):
        try:
            with socket.create_connection((host, 443), timeout=3):
                return True
        except OSError:
            continue
    try:
        with urllib.request.urlopen("https://www.youtube.com", timeout=4) as r:
            return r.status < 500
    except Exception:
        return False


def print_box(message: str) -> None:
    print("\n" + "=" * 64)
    print(message)
    print("=" * 64)


def wait_for_path(path: Path, label: str, create: bool = False) -> bool:
    """Retry or wait when a drive or folder is unavailable."""
    while True:
        try:
            if create:
                path.mkdir(parents=True, exist_ok=True)
            if path.exists():
                return True
        except OSError:
            pass

        print_box(
            f"{label} is not available:\n  {path}\n\n"
            "The drive may be disconnected or the folder may have been moved.\n"
            "Reconnect it, then press Enter to retry, type 'w' to auto-wait, or 'q' to quit."
        )
        try:
            choice = input("  [Enter = retry / w = wait / q = quit] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nStopped.")
            return False
        if choice == "q":
            return False
        if choice == "w":
            print("  Waiting for the path to reappear (checking every 5s; Ctrl+C to stop)...")
            try:
                while True:
                    try:
                        if path.exists():
                            break
                    except OSError:
                        pass
                    time.sleep(5)
                    print(".", end="", flush=True)
            except KeyboardInterrupt:
                print("\nStopped.")
                return False
            print(f"\n  {label} is back. Continuing...")
            return True


def safe_write(path: Path, text: str, append: bool = False) -> bool:
    """Write or append text, waiting if the drive disappears."""
    mode = "a" if append else "w"

    def write() -> None:
        with path.open(mode, encoding="utf-8") as f:
            f.write(text)

    try:
        write()
        return True
    except OSError:
        print(f"  ! Could not write {path.name} (drive disconnected?).")
        if wait_for_path(path.parent, "Drive / folder", create=True):
            try:
                write()
                return True
            except OSError as e:
                print(f"  ! Still cannot write {path.name}: {e}")
        return False


def has_ytdlp_module() -> bool:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "yt_dlp", "--version"],
            capture_output=True,
            text=True,
        )
        return r.returncode == 0
    except Exception:
        return False


def has_ytdlp_exe() -> str | None:
    return shutil.which("yt-dlp") or shutil.which("yt-dlp.exe")


def download_ytdlp_exe(dest: Path) -> bool:
    if not is_online():
        print_box(OFFLINE_MSG)
        sys.exit(0)
    url = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
    print(f"yt-dlp not found. Downloading it to:\n  {dest}")
    try:
        urllib.request.urlretrieve(url, dest)
        print("Download complete.\n")
        return dest.exists()
    except Exception as e:
        print(f"Could not download yt-dlp.exe: {e}")
        return False


def install_ytdlp_pip() -> bool:
    if not is_online():
        print_box(OFFLINE_MSG)
        sys.exit(0)
    print("yt-dlp not found. Trying: pip install -U yt-dlp ...")
    try:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"])
        if r.returncode == 0 and has_ytdlp_module():
            print("yt-dlp installed.\n")
            return True
    except Exception as e:
        print(f"pip install failed: {e}")
    return False


def ensure_ytdlp(base: Path) -> list[str]:
    """Return the command prefix to run yt-dlp, installing it if needed."""
    if has_ytdlp_module():
        return [sys.executable, "-m", "yt_dlp"]
    exe = has_ytdlp_exe()
    if exe:
        return [exe]
    if install_ytdlp_pip():
        return [sys.executable, "-m", "yt_dlp"]
    local_exe = base / "yt-dlp.exe"
    if local_exe.exists():
        return [str(local_exe)]
    if sys.platform.startswith("win") and download_ytdlp_exe(local_exe):
        return [str(local_exe)]
    print("\nERROR: Could not install yt-dlp automatically.")
    print("Install it manually with:  pip install -U yt-dlp")
    print("Or download yt-dlp.exe from: https://github.com/yt-dlp/yt-dlp/releases/latest")
    sys.exit(1)


def check_cookies(cookies_file: Path) -> None:
    """Warn if a Netscape cookie file has expired or no valid cookies."""
    now = int(time.time())
    valid = expired = 0
    try:
        for line in cookies_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 7:
                continue
            try:
                expires = int(parts[4])
            except ValueError:
                continue
            if expires == 0 or expires > now:
                valid += 1
            else:
                expired += 1
    except OSError as e:
        print(f"  ! Could not read {cookies_file.name}: {e}")
        return
    if valid == 0:
        print(f"  ! {cookies_file.name} has no valid cookies. Re-export it if downloads fail.")
    elif expired:
        print(f"  ! {expired} expired cookie(s) in {cookies_file.name}; {valid} valid.")


def config_dir() -> Path:
    """Protected per-user folder, away from downloads and project clutter."""
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
        return base / CONFIG_APP
    xdg = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg) if xdg else (Path.home() / ".config")
    return base / CONFIG_APP_LOWER


def default_cookies_path(create: bool = True) -> Path:
    path = config_dir() / COOKIES_FILE
    if create and not path.exists():
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(COOKIE_TEMPLATE, encoding="utf-8")
        except OSError:
            pass
    return path


def has_cookie_data(path: Path) -> bool:
    """True when a Netscape cookie file has at least one non-comment line."""
    try:
        return any(
            ln.strip() and not ln.lstrip().startswith("#")
            for ln in path.read_text(encoding="utf-8", errors="ignore").splitlines()
        )
    except OSError:
        return False


def cookie_file_score(path: Path, site: str) -> int:
    """Score a Netscape cookie file for a site (logged-in session cookies win)."""
    domains = SITE_DOMAINS.get(site, (f"{site}.com", site))
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return 0
    score = 0
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 7:
            continue
        domain = parts[0].lower().lstrip(".")
        if not any(domain == d or domain.endswith("." + d) for d in domains):
            continue
        score += 5 if parts[5] in AUTH_COOKIE_NAMES else 1
    return score


def effective_cookie_path(url: str, explicit: Path | None) -> Path | None:
    """Explicit path wins; otherwise pick the best cookie file for this site.

    Order (per-site local > local > protected per-site > protected default)
    is used as a tie-breaker, so a Facebook-only local file never overrides
    logged-in YouTube cookies in the protected default (and vice versa).
    """
    if explicit is not None:
        return explicit if has_cookie_data(explicit) else None
    site = site_of(url)
    candidates = (
        BASE / COOKIES_DIR / f"{site}.txt",
        BASE / COOKIES_FILE,
        config_dir() / COOKIES_DIR / f"{site}.txt",
        DEFAULT_COOKIE_FILE,
    )
    best: Path | None = None
    best_score = 0
    for candidate in candidates:
        try:
            if candidate.exists() and has_cookie_data(candidate):
                score = cookie_file_score(candidate, site)
                if score > best_score:
                    best, best_score = candidate, score
        except OSError:
            pass
    return best


def cookie_args_for(url: str, browser: str, use_cookies: bool, explicit: Path | None = None) -> list[str]:
    """Choose an explicit cookie file, local/default cookies, or browser cookies."""
    if not use_cookies:
        return []
    path = effective_cookie_path(url, explicit)
    if path:
        return ["--cookies", str(path)]
    if browser:
        return ["--cookies-from-browser", browser]
    return []


def cookie_source_summary(explicit: Path | None) -> tuple[str, Path | None]:
    """Describe configured cookie sources; best match is chosen per site."""
    if explicit is not None:
        return f"{explicit} (explicit)", explicit
    found = []
    for path, label in (
        (BASE / COOKIES_DIR, "local per-site"),
        (BASE / COOKIES_FILE, "local"),
        (config_dir() / COOKIES_DIR, "default per-site"),
        (DEFAULT_COOKIE_FILE, "protected default"),
    ):
        try:
            if path.is_dir():
                if any(p.is_file() and has_cookie_data(p) for p in path.glob("*.txt")):
                    found.append(f"{path} ({label})")
            elif path.exists() and has_cookie_data(path):
                found.append(f"{path} ({label})")
        except OSError:
            pass
    if not found:
        return f"empty - run sd --edit-cookies to paste cookies ({DEFAULT_COOKIE_FILE})", None
    if len(found) == 1:
        return found[0], None
    return "best match per site from " + " + ".join(found), None


def describe_cookies(args: list[str]) -> str:
    if not args:
        return "none"
    if args[0] == "--cookies":
        return Path(args[1]).name
    return f"browser ({args[1]})"


def progress_bar(done: int, total: int, width: int = 24) -> str:
    filled = int(width * done / total) if total else 0
    return "[" + "#" * filled + "-" * (width - filled) + f"] {done}/{total}"


def fmt_size(num_bytes: int) -> str:
    value = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} GB"


def fmt_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes}m {secs:02d}s"


def snapshot(folder: Path) -> dict[Path, tuple[int, int]]:
    if not folder.exists():
        return {}
    return {
        p: (p.stat().st_size, p.stat().st_mtime_ns)
        for p in folder.iterdir()
        if p.is_file()
    }


def id_from_url(url: str) -> str | None:
    """Get the video ID from a link so filenames can be checked offline."""
    patterns = (
        r"/reel/(\d+)",                    # Facebook / TikTok / Instagram numeric
        r"/video/(\d+)",                   # TikTok / Facebook
        r"/videos/(\d+)",                  # Facebook
        r"[?&]v=([\w-]{11})",              # YouTube watch
        r"/shorts/([\w-]{11})",            # YouTube Shorts
        r"/live/([\w-]{11})",              # YouTube live
        r"/embed/([\w-]{11})",             # YouTube embed
        r"youtu\.be/([\w-]{11})",          # YouTube short link
        r"/status/(\d+)",                  # X / Twitter
        r"/reel/([\w-]{6,})",              # Instagram Reel
        r"/p/([\w-]{6,})",                 # Instagram post
        r"/tv/([\w-]{6,})",                # Instagram TV
        r"vimeo\.com/(\d+)",               # Vimeo
    )
    for pattern in patterns:
        m = re.search(pattern, url, re.IGNORECASE)
        if m:
            return m.group(1)
    return None


def is_fb_tab(url: str) -> bool:
    """Facebook page tabs like /<page>/reels/ have no yt-dlp listing extractor."""
    if site_of(url) != "facebook":
        return False
    parts = urllib.parse.urlparse(url).path.rstrip("/").lower().split("/")
    return len(parts) >= 2 and parts[-1] in ("reels", "videos", "posts")


def existing_for_id(site_dir: Path, rid: str | None) -> list[Path]:
    """Find files whose names begin with this link's ID."""
    if not rid or not site_dir.exists():
        return []
    try:
        return sorted(
            p for p in site_dir.iterdir()
            if p.is_file()
            and (p.stem == rid or p.name.startswith(rid + "_") or p.name.startswith(rid + "."))
        )
    except OSError:
        return []


def probe_metadata(url: str, ytdlp: list[str], cookie_args: list[str], audio: bool, height: int = DEFAULT_QUALITY) -> dict | None:
    """Get expected extension and size from yt-dlp without downloading."""
    cmd = ytdlp + [
        "--simulate",
        "--no-playlist",
        "--no-warnings",
        "--print", "%(id)s\t%(ext)s\t%(filesize|filesize_approx)s",
    ] + quality_args(height, audio, False) + js_runtime_args() + cookie_args + [url]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        lines = [line for line in r.stdout.strip().splitlines() if "\t" in line]
        if not lines:
            return None
        parts = lines[-1].split("\t")
        if len(parts) < 3:
            return None
        try:
            size = int(float(parts[2] or 0))
        except ValueError:
            size = 0
        return {"id": parts[0], "ext": "mp3" if audio else parts[1], "size": size}
    except Exception:
        return None


# Only user-supplied files count as local data; generated files don't
LOCAL_DATA_MARKERS = (URLS_FILE, COOKIES_FILE, COOKIES_DIR)


def has_local_data(folder: Path) -> bool:
    """Only user-supplied cookie/link files count; Windows' built-in Cookies folder does not."""
    try:
        if (folder / URLS_FILE).is_file() or (folder / COOKIES_FILE).is_file():
            return True
        cookie_dir = folder / COOKIES_DIR
        return cookie_dir.is_dir() and any(
            p.is_file() and p.suffix.lower() == ".txt" for p in cookie_dir.iterdir()
        )
    except OSError:
        return False


def persist_env_var(name: str, value: Path | str) -> None:
    """Save a default setting permanently for the current user."""
    value = str(value)
    if os.name == "nt":
        res = subprocess.run(["setx", name, value], capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError((res.stderr or res.stdout or "setx failed").strip())
        print_box(f"Saved {name} = {value}\n  Opens in newly started terminals.")
    else:
        shell = os.environ.get("SHELL", "")
        profile = Path.home() / (".zshrc" if shell.endswith("zsh") else ".bashrc")
        line = f'export {name}="{value}"'
        lines = profile.read_text(encoding="utf-8", errors="ignore").splitlines() if profile.exists() else []
        lines = [ln for ln in lines if not re.match(rf"^\s*export\s+{name}=", ln)]
        lines.append(line)
        profile.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print_box(f"Saved {name} = {value} in {profile}\n  Restart your terminal or run: source {profile}")
    os.environ[name] = value


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def settings_file_path(create: bool = True) -> Path:
    """Single easy-to-edit settings.txt next to the protected default cookies.txt."""
    path = config_dir() / SETTINGS_FILE
    try:
        if not path.exists():
            if create:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(SETTINGS_TEMPLATE, encoding="utf-8")
            return path
        if create:
            # Add newly introduced keys to an older settings.txt without touching saved values
            existing = path.read_text(encoding="utf-8", errors="ignore")
            key_re = re.compile(r"^\s*#? ?([A-Z][A-Z0-9_]*)\s*=")
            keys = set()
            for ln in existing.splitlines():
                m = key_re.match(ln)
                if m:
                    keys.add(m.group(1))
            additions = []
            for ln in SETTINGS_TEMPLATE.splitlines():
                m = key_re.match(ln)
                if m and m.group(1) not in keys:
                    additions.append("# " + ln.lstrip("# ").strip())
            if additions:
                with path.open("a", encoding="utf-8") as f:
                    f.write("\n" + "\n".join(additions) + "\n")
    except OSError:
        pass
    return path


def load_settings(path: Path) -> dict[str, str]:
    """Parse KEY=VALUE lines from settings.txt."""
    result: dict[str, str] = {}
    try:
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            result[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        pass
    return result


def save_setting(key: str, value, path: Path | None = None) -> None:
    """Write one key into settings.txt, preserving comments and other lines."""
    path = path or settings_file_path()
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines() if path.exists() else []
    except OSError:
        lines = []
    prefix = key + "="
    # Match an active line or a single '# ' commented template line (not quick examples)
    key_re = re.compile(r"^\s*#? ?" + re.escape(key) + r"\s*=")
    for idx, line in enumerate(lines):
        if key_re.match(line):
            lines[idx] = f"{prefix}{value}"
            break
    else:
        lines.append(f"{prefix}{value}")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        os.environ[key] = str(value)
    except OSError as e:
        print_box(f"Could not save {key} to {path}:\n  {e}")


def apply_settings(path: Path) -> None:
    """Apply non-blank settings.txt values over inherited environment defaults."""
    for key, value in load_settings(path).items():
        if value:
            os.environ[key] = value


def env_flag(key: str) -> bool:
    return os.environ.get(key, "").strip().lower() in ("1", "true", "yes", "on")


def parse_min_free(raw) -> float:
    """Low-space threshold in GiB; 0 disables the check."""
    try:
        return max(0.0, float(str(raw).strip()))
    except (TypeError, ValueError):
        return MIN_FREE_GIB


def min_free_bytes(args) -> int:
    raw = args.min_free
    if raw is None:
        raw = os.environ.get(MIN_FREE_ENV)
    return int(parse_min_free(raw) * 1024 ** 3)


def parse_quality(raw) -> int:
    """Max video height in pixels; 0 means best available (no cap)."""
    text = str(DEFAULT_QUALITY if raw is None else raw).strip().lower()
    if text in ("", "best", "max", "any", "none", "0"):
        return 0
    m = re.search(r"(\d+)", text)
    return int(m.group(1)) if m else DEFAULT_QUALITY


def js_runtime_args() -> list[str]:
    """Enable yt-dlp's JS challenge solver when a supported runtime is available."""
    wanted = os.environ.get(JS_RUNTIME_ENV, "").strip().lower()
    if wanted in ("none", "off", "false", "0"):
        return []
    runtime = wanted if wanted in JS_RUNTIMES else next(
        (name for name in JS_RUNTIMES if shutil.which(name)), ""
    )
    if not runtime:
        return []
    return ["--js-runtimes", runtime, "--remote-components", "ejs:github"]


def quality_args(height: int, audio: bool, listing: bool) -> list[str]:
    """Pick the best format at or below height (highest below it if unavailable)."""
    if listing or audio or height <= 0:
        return []
    # yt-dlp height filter is an upper bound, so if 720p is missing it picks
    # the highest available below 720p; /best is a last-resort fallback.
    return ["-f", f"bv*[height<={height}]+ba/b[height<={height}]/best[height<={height}]/best"]


def nearest_existing(path: Path) -> Path:
    """Walk up to the closest existing directory on the same drive."""
    current = path
    while not current.exists():
        parent = current.parent
        if parent == current:
            break
        current = parent
    return current


def free_space(path: Path) -> int | None:
    """Free bytes on the drive holding path."""
    try:
        return shutil.disk_usage(nearest_existing(path)).free
    except OSError:
        return None


def apply_output_path(raw: str, min_bytes: int) -> Path | None:
    """Validate a typed folder path, create it and optionally save it as default."""
    new_root = Path(raw.strip().strip('"').strip("'")).expanduser().resolve()
    if not wait_for_path(new_root, "New downloads folder", create=True):
        return None
    new_free = free_space(new_root)
    if min_bytes and new_free is not None and new_free < min_bytes:
        print(f"  ! That drive also has little space ({fmt_size(new_free)}). Pick another path.")
        return None
    print(f"  Output folder for the remaining items: {new_root}{os.sep}<site>{os.sep}")
    if ask("  Save as the permanent downloads folder? [y/N]: ").lower() in ("y", "yes"):
        save_setting("SOCIAL_DL_DOWNLOADS", str(new_root))
    return new_root


def choose_output_folder(out_root: Path, min_bytes: int) -> Path | None:
    """Low-space prompt: switch output folder, pause, continue anyway, or quit."""
    free = free_space(out_root)
    print_box(
        "Low disk space on the downloads drive!\n"
        f"  Current folder: {out_root}\n"
        f"  Free space:     {fmt_size(free) if free is not None else 'unknown'} "
        f"(warning below {min_bytes / 1024 ** 3:g} GiB)\n\n"
        "Paste a new downloads folder path for the remaining items (e.g. G:\\Videos),\n"
        "type 'p' to pause, press Enter to continue anyway, or 'q' to quit."
    )
    while True:
        raw = ask("  [new folder / p = pause / Enter = continue anyway / q = quit] ")
        low = raw.lower()
        if low in ("q", "quit"):
            return None
        if low in ("p", "pause"):
            print_box(
                "Paused. Free up space or plug in another drive.\n"
                "  Press Enter to resume, paste a new folder path for the remaining items,\n"
                "  or type 'q' to quit."
            )
            resume = ask("  [Enter = resume / new folder / q = quit] ")
            if resume.lower() in ("q", "quit"):
                return None
            if not resume:
                print("  Resuming on the current drive.")
                return out_root
            raw = resume
        elif not raw:
            print("  Continuing on the current drive.")
            return out_root
        new_root = apply_output_path(raw, min_bytes)
        if new_root is not None:
            return new_root


def pending_console_line() -> str | None:
    """Read a command typed between downloads without blocking (TTY only)."""
    if not sys.stdin.isatty():
        return None
    try:
        if os.name == "nt":
            import msvcrt
            ready = msvcrt.kbhit()
        else:
            import select
            ready = bool(select.select([sys.stdin], [], [], 0)[0])
        return ask("  > ") if ready else None
    except Exception:
        return None


def open_with_editor(path: Path, editor: str | None = None) -> bool:
    """Open a text file in Notepad (Windows), mousepad/kate (Linux) or TextEdit (Mac)."""
    custom = editor or os.environ.get(EDITOR_ENV) or os.environ.get("VISUAL") or os.environ.get("EDITOR")
    if custom:
        try:
            subprocess.Popen(custom.split() + [str(path)])
            return True
        except OSError as e:
            print(f"  ! Could not start editor '{custom}': {e}")

    if os.name == "nt":
        for name in ("notepad.exe", "notepad"):
            try:
                subprocess.Popen([name, str(path)])
                return True
            except OSError:
                continue
    elif sys.platform == "darwin":
        for cmd in (["open", "-t"], ["nano"], ["vim"], ["vi"]):
            if shutil.which(cmd[0]):
                if cmd[0] == "open":
                    subprocess.Popen(cmd + [str(path)])
                else:
                    subprocess.run(cmd + [str(path)])
                return True
    else:
        for name in ("mousepad", "kate", "gedit", "kwrite", "xed", "pluma", "leafpad", "xdg-open"):
            if shutil.which(name):
                subprocess.Popen([name, str(path)])
                return True
        for name in ("nano", "vim", "vi"):
            if shutil.which(name):
                subprocess.run([name, str(path)])
                return True
    return False


def open_folder(path: Path) -> bool:
    """Open a folder in Explorer (Windows), Finder (Mac) or the file manager (Linux)."""
    path.mkdir(parents=True, exist_ok=True)
    cmd = (["explorer", str(path)] if os.name == "nt"
           else ["open", str(path)] if sys.platform == "darwin"
           else ["xdg-open", str(path)])
    try:
        subprocess.Popen(cmd)
        return True
    except OSError:
        return False


def collector_script() -> str:
    """Read the bundled Facebook Reels browser console collector (collect.js)."""
    bundled = Path(__file__).resolve().parent / "collect.js"
    if bundled.is_file():
        return bundled.read_text(encoding="utf-8")
    repo_copy = Path(__file__).resolve().parent.parent.parent / "collect.js"
    return repo_copy.read_text(encoding="utf-8")


def copy_to_clipboard(text: str) -> bool:
    """Copy text to the system clipboard; return True on success."""
    cmds = (
        [["clip"]] if os.name == "nt"
        else [["pbcopy"]] if sys.platform == "darwin"
        else [["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]]
    )
    for cmd in cmds:
        if shutil.which(cmd[0]):
            try:
                p = subprocess.run(
                    cmd, input=text.encode("utf-8"),
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                )
                if p.returncode == 0:
                    return True
            except (OSError, subprocess.TimeoutExpired):
                continue
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        root.destroy()
        return True
    except Exception:
        return False


def resolve_base(args, cwd: Path, env_home: str) -> Path:
    if args.home:
        return Path(args.home).expanduser().resolve()
    if has_local_data(cwd):
        return cwd
    if env_home:
        return Path(env_home).expanduser().resolve()
    return cwd


def default_downloads_root() -> Path:
    """Built-in default download root: <user>/Videos/<app name>."""
    return Path.home() / "Videos" / APP_DOWNLOADS_DIR


def resolve_out_root(args, base: Path, cwd: Path | None = None) -> Path:
    """Download root; per-site subfolders are always added under it."""
    if args.out:
        return Path(args.out).expanduser().resolve()
    mode = (getattr(args, "out_mode", None) or os.environ.get(OUT_MODE_ENV) or OUT_MODE_DEFAULT).strip().lower()
    if mode == OUT_MODE_CURRENT:
        return (cwd or Path.cwd()).resolve()
    custom = os.environ.get("SOCIAL_DL_DOWNLOADS", "").strip()
    return Path(custom).expanduser().resolve() if custom else default_downloads_root()


def resolve_urls_path(args, base: Path) -> Path:
    """Exact urls.txt path; SOCIAL_DL_URLS / --urls-file keeps it independent of cwd."""
    raw = getattr(args, "urls_file", None) or os.environ.get(URLS_ENV, "").strip()
    return Path(raw).expanduser().resolve() if raw else base / URLS_FILE


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sd",
        description=(
            "Download videos/Reels from direct links or entire channels using yt-dlp.\n"
            "Developed by Blessed Tanaka Saunyama (https://saunymabt.dev)"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  sd\n"
            "  sd https://www.facebook.com/reel/123456/ https://x.com/user/status/789/\n"
            "  sd -l 20 https://www.youtube.com/@SomeChannel/videos\n"
            "  sd --after 20260101 https://www.tiktok.com/@creator\n"
            "  sd --list https://www.youtube.com/@SomeChannel/videos\n"
            "  sd listed.txt\n"
            "  sd --audio https://www.youtube.com/watch?v=VIDEO_ID\n"
            "  sd failed.txt\n"
            "  sd --cookies-path\n"
            "  sd --edit-cookies\n"
            "  sd --install-cookies C:\\Downloads\\cookies.txt\n"
            "  sd --show-paths\n"
            "  sd --urls\n"
            "  sd --settings\n"
            "  sd --quality 1080\n"
            "  sd --min-free 10\n"
            "  sd --set-home C:\\path\\to\\reels-data\n"
            "  sd --set-out D:\\Videos\n"
        ),
    )
    parser.add_argument(
        "urls", nargs="*", metavar="URL_OR_FILE",
        help="Direct link(s), channel/profile URL(s), or a text file of links. Default: urls.txt",
    )
    parser.add_argument(
        "-l", "--limit", type=int, metavar="N",
        help="Max items per channel/playlist (e.g. -l 20)",
    )
    parser.add_argument(
        "--after", metavar="YYYYMMDD",
        help="Only items uploaded on/after this date (e.g. --after 20260101)",
    )
    parser.add_argument(
        "--settings", "--edit-settings", "--open-settings", action="store_true", dest="settings",
        help=f"Open {SETTINGS_FILE} in an editor (Notepad / mousepad / kate / TextEdit) and exit",
    )
    parser.add_argument(
        "--settings-path", action="store_true",
        help=f"Print the {SETTINGS_FILE} path and exit",
    )
    parser.add_argument(
        "--show-settings", action="store_true",
        help=f"Print the contents of {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--reset-settings", action="store_true",
        help=f"Restore the default {SETTINGS_FILE} (use --yes to skip confirmation)",
    )
    parser.add_argument(
        "-q", "--quality", metavar="HEIGHT",
        help=f"Max video height in pixels (default: {DEFAULT_QUALITY}; picks highest available <= HEIGHT; 'best' for no cap)",
    )
    parser.add_argument(
        "--set-quality", metavar="HEIGHT",
        help=f"Save max video height into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--min-free", type=float, metavar="GIB",
        help=f"Warn and offer a new output drive below this free space (default: {MIN_FREE_GIB:g} GiB; 0 disables; env: {MIN_FREE_ENV})",
    )
    parser.add_argument(
        "--set-min-free", type=float, metavar="GIB",
        help=f"Save low-space threshold into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "-b", "--browser", metavar="NAME",
        help=f"Browser for cookies: chrome, edge, firefox, ... or none (default: {COOKIES_FROM_BROWSER})",
    )
    parser.add_argument(
        "--set-browser", metavar="NAME",
        help=f"Save default browser for cookies into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--js-runtime", choices=(*JS_RUNTIMES, "auto", "none"), metavar="NAME",
        help="JS runtime for YouTube challenges for this run: auto, deno, node, bun, quickjs, qjs, none",
    )
    parser.add_argument(
        "--set-js-runtime", choices=(*JS_RUNTIMES, "auto", "none"), metavar="NAME",
        help=f"Save JS runtime setting into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--set-editor", metavar="CMD",
        help=f"Save default editor into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--set-audio", metavar="true|false",
        help=f"Save audio-only MP3 default into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--set-limit", type=int, metavar="N",
        help=f"Save max items per channel/playlist into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--set-after", metavar="YYYYMMDD",
        help=f"Save upload-date filter into {SETTINGS_FILE} and exit",
    )
    parser.add_argument(
        "--cookies", "--cookies-file", metavar="PATH", dest="cookies",
        help="Use this exact cookies.txt (overrides local and protected default cookies)",
    )
    parser.add_argument(
        "--set-cookies", metavar="PATH",
        help="Save a custom cookies.txt path into settings.txt and exit",
    )
    parser.add_argument(
        "--cookies-path", action="store_true",
        help="Print the protected default cookies.txt path and exit",
    )
    parser.add_argument(
        "--edit-cookies", "--open-cookies", action="store_true", dest="edit_cookies",
        help="Open the protected default cookies.txt in an editor and exit",
    )
    parser.add_argument(
        "--install-cookies", "--save-cookies", metavar="PATH", dest="install_cookies",
        help="Copy an exported cookies.txt into the protected default location and exit",
    )
    parser.add_argument(
        "--reset-cookies", action="store_true",
        help="Clear the protected default cookies.txt (use --yes to skip confirmation)",
    )
    parser.add_argument(
        "--editor", metavar="CMD",
        help="Editor command for --edit-cookies (e.g. 'code --wait' or 'nano')",
    )
    parser.add_argument("--no-cookies", action="store_true", help="Do not use any cookies")
    parser.add_argument("--audio", action="store_true", help="Extract audio only (MP3)")
    parser.add_argument(
        "--list", action="store_true",
        help="List channel items and append them to a text file",
    )
    parser.add_argument(
        "--list-file", metavar="PATH",
        help=f"File for --list results (default: {LIST_FILE} in the data folder)",
    )
    parser.add_argument(
        "-s", "--site", metavar="NAME",
        help="Force output subfolder name (default: auto-detected from URL)",
    )
    parser.add_argument(
        "--home", metavar="PATH",
        help="Data folder for urls.txt, cookies.txt, archive.txt (overrides local and saved defaults)",
    )
    parser.add_argument(
        "-o", "--out", metavar="PATH",
        help=f"Downloads folder for this run (overrides out mode and saved path; default: {default_downloads_root()})",
    )
    parser.add_argument(
        "--out-mode", choices=(OUT_MODE_DEFAULT, OUT_MODE_CURRENT), metavar="MODE",
        help=f"Download root for this run: {OUT_MODE_DEFAULT} = <user>/Videos/{APP_DOWNLOADS_DIR}, "
             f"{OUT_MODE_CURRENT} = current folder (overridden by -o/--out)",
    )
    parser.add_argument(
        "--set-out-mode", choices=(OUT_MODE_DEFAULT, OUT_MODE_CURRENT), metavar="MODE",
        help="Save default download root mode into settings.txt and exit",
    )
    parser.add_argument(
        "--set-home", metavar="PATH",
        help="Save the default data folder into settings.txt and exit",
    )
    parser.add_argument(
        "--set-out", metavar="PATH",
        help="Save the default downloads folder into settings.txt and exit",
    )
    parser.add_argument(
        "--urls", "--edit-urls", "--open-urls", action="store_true", dest="edit_urls",
        help="Open urls.txt in an editor to paste links (creates it if missing) and exit",
    )
    parser.add_argument(
        "--urls-path", action="store_true",
        help="Print the exact urls.txt path and exit",
    )
    parser.add_argument(
        "--urls-file", metavar="PATH",
        help="Use this exact urls.txt path for this run (overrides data folder)",
    )
    parser.add_argument(
        "--set-urls", metavar="PATH",
        help="Save a fixed urls.txt path into settings.txt and exit",
    )
    parser.add_argument(
        "--show-paths", "--paths", action="store_true", dest="show_paths",
        help="Print all resolved folders and files (data, downloads, cookies) and exit",
    )
    parser.add_argument(
        "--open-home", action="store_true",
        help="Open the data folder in Explorer / Finder / file manager and exit",
    )
    parser.add_argument(
        "--open-out", action="store_true",
        help="Open the downloads folder in Explorer / Finder / file manager and exit",
    )
    parser.add_argument(
        "--yes", action="store_true",
        help="Answer yes to confirmation prompts (e.g. --reset-cookies --yes)",
    )
    parser.add_argument(
        "--collector", "--collect", action="store_true",
        help="Print the Facebook Reels browser console collector (collect.js) in the terminal",
    )
    parser.add_argument(
        "--copy-collect", "--copy-collector", "--clip-collect", action="store_true",
        help="Copy collect.js (Facebook Reels browser console collector) to the clipboard",
    )
    parser.add_argument(
        "--version", action="version",
        version=f"Social Downloader {__version__} - {__author__} ({__website__})",
    )
    return parser


def main() -> None:
    global BASE, DEFAULT_COOKIE_FILE
    # Windows consoles often use cp1252; never crash on Unicode in video titles
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(errors="replace")
            except (OSError, ValueError):
                pass
    args = build_parser().parse_intermixed_args()
    simple = [s.lower().replace("_", "-") for s in args.urls]
    if simple == ["copy-collect"]:
        args.copy_collect = True
        args.urls = []
    elif simple == ["collect"]:
        args.collector = True
        args.urls = []
    settings = settings_file_path()
    apply_settings(settings)
    if args.js_runtime:
        os.environ[JS_RUNTIME_ENV] = args.js_runtime

    if args.copy_collect:
        if copy_to_clipboard(collector_script()):
            print("Copied collect.js to clipboard.")
            print("Paste it into your browser DevTools Console (F12 -> Console) on the Facebook Reels tab.")
            print("To print it in the terminal instead: sd collect  (or sd --collector)")
        else:
            print_box(
                "Could not access the system clipboard.\n"
                "  Print the script instead: sd collect  (or sd --collector)"
            )
        return
    if args.collector:
        print(collector_script(), end="")
        return

    setters = (
        ("SOCIAL_DL_HOME", args.set_home, lambda s: str(Path(s).expanduser().resolve())),
        ("SOCIAL_DL_DOWNLOADS", args.set_out, lambda s: str(Path(s).expanduser().resolve())),
        (OUT_MODE_ENV, args.set_out_mode, lambda s: str(s).strip().lower()),
        (URLS_ENV, args.set_urls, lambda s: str(Path(s).expanduser().resolve())),
        (COOKIES_ENV, args.set_cookies, lambda s: str(Path(s).expanduser().resolve())),
        (QUALITY_ENV, args.set_quality, lambda s: str(parse_quality(s) or "best")),
        (MIN_FREE_ENV, args.set_min_free, lambda v: f"{parse_min_free(v):g}"),
        (BROWSER_ENV, args.set_browser, lambda s: str(s).strip()),
        (JS_RUNTIME_ENV, args.set_js_runtime, lambda s: str(s).strip().lower()),
        (EDITOR_ENV, args.set_editor, lambda s: str(s).strip()),
        (AUDIO_ENV, args.set_audio, lambda s: "true" if str(s).strip().lower() in ("1", "true", "yes", "on") else "false"),
        (LIMIT_ENV, args.set_limit, lambda v: str(v)),
        (AFTER_ENV, args.set_after, lambda s: str(s).strip()),
    )
    if any(raw is not None and str(raw).strip() for _, raw, _ in setters):
        for key, raw, convert in setters:
            if raw is not None and str(raw).strip():
                save_setting(key, convert(raw), settings)
        if args.set_out and not args.set_out_mode and os.environ.get(OUT_MODE_ENV, "").strip().lower() == OUT_MODE_CURRENT:
            save_setting(OUT_MODE_ENV, OUT_MODE_DEFAULT, settings)
        print(f"Saved to: {settings}   (open with: sd --settings)")
        return

    if args.settings_path:
        print(settings)
        return
    if args.show_settings:
        try:
            print(settings.read_text(encoding="utf-8", errors="ignore"), end="")
        except OSError:
            print_box(f"Could not read {settings}")
        return
    if args.settings:
        print(f"Opening: {settings}")
        if not open_with_editor(settings, args.editor):
            print_box(
                f"Could not open an editor automatically.\n"
                f"  Open this file yourself: {settings}\n"
                '  Or set one: --editor "notepad" / --editor "mousepad" / --editor "nano"'
            )
        return
    if args.reset_settings:
        if not args.yes:
            ans = ask(f"Reset settings in {settings} to defaults? [y/N]: ")
            if ans.lower() not in ("y", "yes"):
                print("Nothing changed.")
                return
        try:
            settings.write_text(SETTINGS_TEMPLATE, encoding="utf-8")
            print(f"Reset settings: {settings}")
        except OSError as e:
            print_box(f"Could not reset settings: {e}")
        return

    DEFAULT_COOKIE_FILE = default_cookies_path()
    if args.cookies_path:
        print(DEFAULT_COOKIE_FILE)
        return
    if args.edit_cookies:
        print(f"Opening: {DEFAULT_COOKIE_FILE}")
        if not open_with_editor(DEFAULT_COOKIE_FILE, args.editor):
            print_box(
                f"Could not open an editor automatically.\n"
                f"  Open this file yourself: {DEFAULT_COOKIE_FILE}\n"
                '  Or set one: --editor "notepad" / --editor "mousepad" / --editor "nano"'
            )
        return
    if args.install_cookies:
        src = Path(args.install_cookies).expanduser().resolve()
        if not src.is_file():
            print_box(f"Cookies file not found:\n  {src}")
            return
        if has_cookie_data(DEFAULT_COOKIE_FILE):
            backup = DEFAULT_COOKIE_FILE.with_name("cookies.bak.txt")
            try:
                backup.write_bytes(DEFAULT_COOKIE_FILE.read_bytes())
                print(f"Backed up previous cookies to: {backup}")
            except OSError as e:
                print(f"  ! Could not back up previous cookies: {e}")
        try:
            DEFAULT_COOKIE_FILE.write_bytes(src.read_bytes())
            print(f"Installed cookies from: {src}")
            print(f"Saved to: {DEFAULT_COOKIE_FILE}")
            check_cookies(DEFAULT_COOKIE_FILE)
        except OSError as e:
            print_box(f"Could not copy cookies: {e}")
        return
    if args.reset_cookies:
        if not args.yes:
            ans = ask(f"Clear cookies in {DEFAULT_COOKIE_FILE}? [y/N]: ")
            if ans.lower() not in ("y", "yes"):
                print("Nothing changed.")
                return
        try:
            DEFAULT_COOKIE_FILE.write_text(COOKIE_TEMPLATE, encoding="utf-8")
            print(f"Cleared cookies: {DEFAULT_COOKIE_FILE}")
        except OSError as e:
            print_box(f"Could not reset cookies: {e}")
        return

    cwd = Path.cwd().resolve()
    BASE = resolve_base(args, cwd, os.environ.get("SOCIAL_DL_HOME", "").strip())
    out_root = resolve_out_root(args, BASE, cwd)
    urls_path = resolve_urls_path(args, BASE)

    if args.urls_path:
        print(urls_path)
        return
    if args.edit_urls:
        print(f"Opening: {urls_path}")
        try:
            urls_path.parent.mkdir(parents=True, exist_ok=True)
            if not urls_path.exists():
                urls_path.write_text(URLS_TEMPLATE, encoding="utf-8")
        except OSError as e:
            print_box(f"Could not create {urls_path}:\n  {e}")
            return
        if not open_with_editor(urls_path, args.editor):
            print_box(
                f"Could not open an editor automatically.\n"
                f"  Open this file yourself: {urls_path}\n"
                '  Or set one: --editor "notepad" / --editor "mousepad" / --editor "nano"'
            )
        return
    list_raw = args.list_file or os.environ.get(LIST_FILE_ENV, "").strip()
    list_path = Path(list_raw).expanduser().resolve() if list_raw else BASE / LIST_FILE
    args.limit = args.limit or (int(os.environ[LIMIT_ENV]) if os.environ.get(LIMIT_ENV, "").strip().isdigit() else None)
    args.after = args.after or os.environ.get(AFTER_ENV, "").strip() or None
    args.site = args.site or os.environ.get(SITE_ENV, "").strip() or None
    args.audio = args.audio or env_flag(AUDIO_ENV)

    explicit_cookies = None
    if args.cookies:
        p = Path(args.cookies).expanduser().resolve()
        if not p.is_file():
            print_box(f"Cookies file not found:\n  {p}\n\nCreate one with: sd --edit-cookies")
            return
        explicit_cookies = p
    elif os.environ.get(COOKIES_ENV, "").strip():
        p = Path(os.environ[COOKIES_ENV].strip()).expanduser().resolve()
        if p.is_file():
            explicit_cookies = p

    if args.show_paths:
        summary, _ = cookie_source_summary(explicit_cookies)
        threshold = parse_min_free(args.min_free if args.min_free is not None else os.environ.get(MIN_FREE_ENV))
        free = free_space(out_root)
        height = parse_quality(args.quality if args.quality is not None else os.environ.get(QUALITY_ENV))
        print_box(
            f"Data folder:       {BASE}\n"
            f"Download root mode:  {(args.out_mode or os.environ.get(OUT_MODE_ENV) or OUT_MODE_DEFAULT).strip().lower()}"
            f"{'  (--out overrides)' if args.out else ''}\n"
            f"Downloads folder:  {out_root}{os.sep}<site>{os.sep}\n"
            f"Free space:        {fmt_size(free) if free is not None else 'unknown'}"
            f"  (warn below {threshold:g} GiB; 0 = off)\n"
            f"Video quality:     {f'{height}p max' if height else 'best available'}\n"
            f"JS runtime:        {js_runtime_args()[1] if js_runtime_args() else 'off'}\n"
            f"Default cookies:   {DEFAULT_COOKIE_FILE}\n"
            f"Settings file:     {settings}\n"
            f"Active cookies:    {summary}\n"
            f"URLs file:         {urls_path}\n"
            f"Clean list:        {BASE / 'clean.txt'}\n"
            f"Listed links:      {list_path}\n"
            f"Failed list:       {BASE / 'failed.txt'}\n"
            f"Download archive:  {BASE / 'archive.txt'}"
        )
        return
    if args.open_home or args.open_out:
        target = BASE if args.open_home else out_root
        if not open_folder(target):
            print_box(f"Could not open folder automatically:\n  {target}")
        return

    if not wait_for_path(BASE, "Data folder", create=True):
        return

    # Determine input: CLI URLs / file, or default urls.txt
    if args.urls:
        joined = " ".join(args.urls)
        first = args.urls[0]
        input_path = Path(first) if Path(first).is_absolute() else BASE / first
        if len(args.urls) == 1 and not first.startswith("http"):
            if not wait_for_path(input_path, "Input file"):
                return
            try:
                raw = input_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                print_box(f"Could not read {input_path.name}. Check the drive and run again.")
                return
            label = first
            urls = clean_urls(raw)
        else:
            urls = clean_urls(joined)
            label = "command line"
    else:
        label = urls_path.name
        if not urls_path.exists():
            safe_write(urls_path, URLS_TEMPLATE)
            print_box(
                f"Created {urls_path}. Paste links into it and run: sd\n"
                f"  Or open it directly: sd --urls"
            )
            return
        try:
            urls = clean_urls(urls_path.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            print_box(f"Could not read {urls_path}. Check the drive and run again.")
            return

    if not urls:
        print_box(f"No valid URLs found.\n  Paste links into {urls_path} (sd --urls) or pass them after: sd")
        return

    browser = (args.browser or os.environ.get(BROWSER_ENV) or COOKIES_FROM_BROWSER).strip()
    if args.no_cookies:
        browser = "none"
    elif browser.lower() == "none":
        browser = ""

    if not args.list and not wait_for_path(out_root, "Downloads folder", create=True):
        return

    min_bytes = min_free_bytes(args)
    height = parse_quality(args.quality if args.quality is not None else os.environ.get(QUALITY_ENV))
    space_waived = False

    def prompt_space() -> tuple[Path | None, bool]:
        """Return (folder or None to quit, whether the user waived space checks)."""
        choice = choose_output_folder(out_root, min_bytes)
        if choice is None:
            return None, False
        return choice, choice == out_root

    if not args.list and min_bytes > 0:
        free = free_space(out_root)
        if free is not None and free < min_bytes:
            new_root, waived = prompt_space()
            if new_root is None:
                print("Stopped.")
                return
            out_root = new_root
            space_waived = waived

    cleaned_path = BASE / "clean.txt"
    safe_write(cleaned_path, "\n".join(urls) + "\n")

    total = len(urls)
    print_box(
        f"Social Downloader v{__version__}  |  {total} URL(s) from {label}\n"
        f"  {__author__}  -  {__website__}\n"
        f"  Data: {BASE}    Clean list: {cleaned_path.name}\n"
        f"  Downloads: {out_root}{os.sep}<site>{os.sep}\n"
        f"  Settings: {settings}  (sd --settings)"
    )
    print(f"Quality: {f'{height}p max (picks highest available <= {height}p)' if height else 'best available'}"
          f"    Free space: {fmt_size(free_space(out_root)) if free_space(out_root) is not None else 'unknown'}"
          f" (warn below {parse_min_free(args.min_free if args.min_free is not None else os.environ.get(MIN_FREE_ENV)):g} GiB)")
    if args.no_cookies:
        print("Cookies: disabled (--no-cookies)")
    elif args.list:
        print("Cookies: none (--list uses no cookies)")
    else:
        summary, chosen = cookie_source_summary(explicit_cookies)
        print(f"Cookies: {summary}")
        print(f"         Browser fallback: {browser or 'off'}")
        if chosen and has_cookie_data(chosen):
            check_cookies(chosen)
    print()

    ytdlp = ensure_ytdlp(out_root)
    ok = skipped = failed = 0
    failed_urls: list[str] = []
    total_bytes = 0
    started = time.monotonic()

    i = 1
    while i <= total:
        url = urls[i - 1]
        done_before = i - 1
        pct = int(done_before / total * 100)
        print(f"{progress_bar(done_before, total)}  {pct:3d}%  |  OK {ok}  SKIP {skipped}  FAIL {failed}")
        print(f"==> [{i}/{total}] {url}")

        typed = pending_console_line()
        if typed:
            low = typed.lower()
            if low in ("q", "quit"):
                print("Stopped by user.")
                break
            if low in ("p", "pause"):
                new_root, waived = prompt_space()
                if new_root is None:
                    break
                if new_root != out_root:
                    out_root = new_root
                    print(f"  Switched output folder for the remaining items: {out_root}\n")
                space_waived = waived
            elif not typed.startswith("http"):
                new_root = apply_output_path(typed, min_bytes)
                if new_root is not None:
                    out_root = new_root
                    space_waived = False
                    print(f"  Switched output folder for the remaining items: {out_root}\n")

        if is_fb_tab(url):
            skipped += 1
            i += 1
            print_box(
                "[SKIP] Facebook page tabs cannot be listed from a link.\n"
                "  Open the Reels tab in your browser, scroll, then run: sd --collector\n"
                "  Paste the copied links into urls.txt and run: sd"
            )
            continue

        site = args.site or site_of(url)
        site_dir = out_root / site
        rid = id_from_url(url)
        online = is_online()
        cookie_args = [] if args.list else cookie_args_for(url, browser, not args.no_cookies, explicit_cookies)

        if not args.list and min_bytes > 0 and not space_waived:
            free = free_space(out_root)
            if free is not None and free < min_bytes:
                new_root, waived = prompt_space()
                if new_root is None:
                    break
                if new_root != out_root:
                    out_root = new_root
                    site_dir = out_root / site
                    print(f"  Switched output folder for the remaining items: {out_root}\n")
                space_waived = waived

        # Check by ID first, then verify size and extension against yt-dlp metadata
        existing = existing_for_id(site_dir, rid) if not args.list else []
        if existing:
            meta = probe_metadata(url, ytdlp, cookie_args, args.audio, height) if online else None
            expected_ext = ("." + meta["ext"].lstrip(".")) if meta and meta["ext"] else None
            expected_size = meta["size"] if meta else 0
            good = []
            for p in existing:
                try:
                    sz = p.stat().st_size
                except OSError:
                    continue
                if expected_ext and p.suffix.lower() != expected_ext.lower():
                    continue  # different format: keep it and download the requested format
                if expected_size and sz < expected_size * 0.9:
                    print(f"  ! Incomplete file ({fmt_size(sz)} of ~{fmt_size(expected_size)}): replacing {p.name}")
                    try:
                        p.unlink()
                    except OSError:
                        pass
                    continue
                if sz > 0:
                    good.append(p)
            if good:
                best = max(good, key=lambda p: p.stat().st_size)
                reason = "name + size + format matched" if meta else "already on disk (offline check)"
                skipped += 1
                i += 1
                print(f"[SKIP] {best.name}  ({fmt_size(best.stat().st_size)}) -- {reason}")
                continue

        if not online and not args.list:
            remaining = total - i + 1
            print_box(OFFLINE_MSG + f"\n  {remaining} URL(s) need a connection (none matched files on disk).")
            break

        action = "listing" if args.list else "downloading"
        print(f"    check: no matching file on disk -- {action}")
        cmd = ytdlp + [
            "-o", str(site_dir / OUTPUT_TEMPLATE),
            "--continue",
            "--no-overwrites",
        ] + quality_args(height, args.audio, args.list)
        if not args.list and rid is None:
            cmd += ["--download-archive", str(BASE / "archive.txt")]
        if sys.platform == "win32":
            cmd.append("--windows-filenames")
        if args.limit:
            cmd += ["--playlist-end", str(args.limit)]
        if args.after:
            cmd += ["--dateafter", args.after]
        if args.audio:
            cmd += ["-x", "--audio-format", "mp3"]
        if args.list:
            cmd += ["--flat-playlist", "--print", "%(title)s | %(id)s | %(url)s"]

        cmd += js_runtime_args() + cookie_args + [url]
        if cookie_args:
            print(f"    cookies: {describe_cookies(cookie_args)}")
        t0 = time.monotonic()

        try:
            if not args.list:
                site_dir.mkdir(exist_ok=True)
            before = snapshot(site_dir)
            if args.list:
                result = subprocess.run(cmd, capture_output=True, text=True)
            else:
                result = subprocess.run(cmd)
            after = snapshot(site_dir)
        except FileNotFoundError:
            print("\nERROR: yt-dlp could not be run. Install with: pip install -U yt-dlp")
            sys.exit(1)
        except OSError:
            print_box("Drive / output path disconnected while downloading.")
            if not wait_for_path(out_root, "Downloads folder", create=True):
                break
            print("  Path is back. Retrying this URL...\n")
            continue

        elapsed = time.monotonic() - t0
        changed = [p for p, meta in after.items() if before.get(p) != meta]
        size = sum(meta[0] for meta in after.values())
        i += 1

        if result.returncode != 0:
            if not args.list and min_bytes > 0 and not space_waived:
                free = free_space(out_root)
                if free is not None and free < min_bytes:
                    new_root, waived = prompt_space()
                    if new_root is None:
                        break
                    if new_root != out_root:
                        out_root = new_root
                        i -= 1  # retry this URL in the new output folder
                        print("  Retrying this URL in the new folder...\n")
                        continue
                    space_waived = waived
            failed += 1
            failed_urls.append(url)
            if args.list and result.stderr.strip():
                print(result.stderr.strip())
            print(f"[FAIL] exit {result.returncode} after {fmt_duration(elapsed)} -- {url}")
            if not is_online():
                remaining = total - i
                print_box(OFFLINE_MSG + (f"\n  Stopped early; {remaining} URL(s) not attempted." if remaining else ""))
                break
        elif args.list:
            lines = [ln for ln in result.stdout.splitlines() if " | " in ln]
            stamp = time.strftime("%Y-%m-%d %H:%M")
            header = f"# {stamp} {site} listing ({len(lines)} item(s))"
            safe_write(list_path, header + "\n" + "\n".join(lines) + "\n", append=True)
            for line in lines[:20]:
                print(line)
            if len(lines) > 20:
                print(f"  ... {len(lines) - 20} more")
            ok += 1
            print(f"[LIST] {len(lines)} item(s) appended to {list_path.name} ({fmt_duration(elapsed)})")
        elif changed:
            ok += 1
            added = sum(after[p][0] - before.get(p, (0, 0))[0] for p in changed)
            total_bytes += added
            if len(changed) == 1:
                print(f"[ OK ] {changed[0].name}  ({fmt_size(after[changed[0]][0])}, {fmt_duration(elapsed)})")
            else:
                print(f"[ OK ] {len(changed)} file(s), {fmt_size(added)} new data  ({fmt_duration(elapsed)})")
        else:
            skipped += 1
            newest = max(after, key=lambda p: after[p][1]) if after else None
            name = newest.name if newest else "(already in archive)"
            print(f"[SKIP] {name}  ({fmt_size(size)})")

    failed_path = BASE / "failed.txt"
    if failed_urls:
        safe_write(failed_path, "\n".join(failed_urls) + "\n")
    elif failed_path.exists():
        try:
            failed_path.unlink()
        except OSError:
            pass

    print_box(
        f"{progress_bar(total, total)}  100%  |  done in {fmt_duration(time.monotonic() - started)}\n"
        f"  OK: {ok}   Skipped: {skipped}   Failed: {failed}   Total: {total}\n"
        f"  New data: {fmt_size(total_bytes)}   Output folder: {out_root}\n"
        + (f"  Failed URLs saved to {failed_path.name} -- retry with: sd failed.txt" if failed_urls else "")
    )


if __name__ == "__main__":
    main()
