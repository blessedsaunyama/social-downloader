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

# ID first so links map to filenames without network access
OUTPUT_TEMPLATE = "%(id)s_%(uploader).40s_%(title).70s.%(ext)s"

# Resolved at the start of main()
BASE = Path.cwd()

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

OFFLINE_MSG = (
    "No internet connection detected.\n"
    "  Reconnect to Wi-Fi / Ethernet and run again:  sd\n"
    "  Already-downloaded videos are skipped, so nothing is lost."
)


def clean_urls(text: str) -> list[str]:
    """Extract unique URLs from pasted text, keeping order."""
    found = re.findall(r"https?://[^\s\"'<>]+", text)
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


def cookie_args_for(url: str, browser: str, use_cookies: bool) -> list[str]:
    """Choose per-site cookie file, cookies.txt, or browser cookies."""
    if not use_cookies:
        return []
    site = site_of(url)
    try:
        per_site = BASE / COOKIES_DIR / f"{site}.txt"
        if per_site.exists() and per_site.stat().st_size > 0:
            return ["--cookies", str(per_site)]
        fallback = BASE / COOKIES_FILE
        if site == "facebook" and fallback.exists() and fallback.stat().st_size > 0:
            return ["--cookies", str(fallback)]
    except OSError:
        pass  # disconnected drive: fall back to browser cookies
    if browser:
        return ["--cookies-from-browser", browser]
    return []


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


def probe_metadata(url: str, ytdlp: list[str], cookie_args: list[str], audio: bool) -> dict | None:
    """Get expected extension and size from yt-dlp without downloading."""
    cmd = ytdlp + [
        "--simulate",
        "--no-playlist",
        "--no-warnings",
        "--print", "%(id)s\t%(ext)s\t%(filesize|filesize_approx)s",
    ] + cookie_args + [url]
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
    try:
        return any((folder / name).exists() for name in LOCAL_DATA_MARKERS)
    except OSError:
        return False


def persist_env_var(name: str, path: Path) -> None:
    """Save a default folder permanently for the current user."""
    value = str(path)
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
            "  sd --audio https://www.youtube.com/watch?v=VIDEO_ID\n"
            "  sd failed.txt\n"
            "  sd --list https://www.youtube.com/@SomeChannel/videos\n"
            "  sd listed.txt\n"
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
        "-b", "--browser", metavar="NAME",
        help=f"Browser for cookies: chrome, edge, firefox, ... or none (default: {COOKIES_FROM_BROWSER})",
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
        help="Downloads folder (default: SOCIAL_DL_DOWNLOADS or <data folder>/downloads)",
    )
    parser.add_argument(
        "--set-home", metavar="PATH",
        help="Permanently save the default data folder (sets SOCIAL_DL_HOME) and exit",
    )
    parser.add_argument(
        "--set-out", metavar="PATH",
        help="Permanently save the default downloads folder (sets SOCIAL_DL_DOWNLOADS) and exit",
    )
    parser.add_argument(
        "--collector", action="store_true",
        help="Print the Facebook Reels browser console collector (collect.js)",
    )
    parser.add_argument(
        "--version", action="version",
        version=f"Social Downloader {__version__} - {__author__} ({__website__})",
    )
    return parser


def main() -> None:
    global BASE
    args = build_parser().parse_intermixed_args()
    if args.collector:
        print((Path(__file__).resolve().parent / "collect.js").read_text(encoding="utf-8"))
        return
    if args.set_home or args.set_out:
        for name, raw in (("SOCIAL_DL_HOME", args.set_home), ("SOCIAL_DL_DOWNLOADS", args.set_out)):
            if raw:
                persist_env_var(name, Path(raw).expanduser().resolve())
        return

    cwd = Path.cwd().resolve()
    env_home = os.environ.get("SOCIAL_DL_HOME", "").strip()
    if args.home:
        BASE = Path(args.home).expanduser().resolve()
    elif has_local_data(cwd):
        BASE = cwd
    elif env_home:
        BASE = Path(env_home).expanduser().resolve()
    else:
        BASE = cwd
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
        urls_path = BASE / URLS_FILE
        label = URLS_FILE
        if not urls_path.exists():
            safe_write(
                urls_path,
                "# Paste any supported video / Reel / channel links here (messy format is OK).\n"
                "# Example: https://www.facebook.com/reel/1234567890/\n",
            )
            print_box(f"Created {URLS_FILE}. Paste links into it and run: sd")
            return
        try:
            urls = clean_urls(urls_path.read_text(encoding="utf-8", errors="ignore"))
        except OSError:
            print_box(f"Could not read {URLS_FILE}. Check the drive and run again.")
            return

    if not urls:
        print_box("No valid URLs found.\n  Paste links into urls.txt or pass them after: sd")
        return

    browser = (args.browser or COOKIES_FROM_BROWSER).strip()
    if args.no_cookies:
        browser = "none"
    elif browser.lower() == "none":
        browser = ""

    custom_out = args.out or os.environ.get("SOCIAL_DL_DOWNLOADS")
    out_root = Path(custom_out).expanduser().resolve() if custom_out else BASE / OUTPUT_DIR
    list_path = Path(args.list_file).expanduser().resolve() if args.list_file else BASE / LIST_FILE
    if not args.list and not wait_for_path(out_root, "Downloads folder", create=True):
        return
    cleaned_path = BASE / "clean.txt"
    safe_write(cleaned_path, "\n".join(urls) + "\n")

    total = len(urls)
    print_box(
        f"Social Downloader v{__version__}  |  {total} URL(s) from {label}\n"
        f"  {__author__}  -  {__website__}\n"
        f"  Data: {BASE}    Clean list: {cleaned_path.name}\n"
        f"  Downloads: {out_root}\\<site>\\"
    )
    if not args.no_cookies:
        fallback = BASE / COOKIES_FILE
        if fallback.exists() and fallback.stat().st_size > 0:
            print(f"Cookies: {fallback.name} (Facebook) / per-site files / browser ({browser or 'off'})")
            check_cookies(fallback)
        else:
            print(f"Cookies: per-site files in {COOKIES_DIR}/ or browser ({browser or 'off'})")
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
        cookie_args = [] if args.list else cookie_args_for(url, browser, not args.no_cookies)

        # Check by ID first, then verify size and extension against yt-dlp metadata
        existing = existing_for_id(site_dir, rid) if not args.list else []
        if existing:
            meta = probe_metadata(url, ytdlp, cookie_args, args.audio) if online else None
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
        ]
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

        cmd += cookie_args + [url]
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
        f"  New data: {fmt_size(total_bytes)}   Folder: {out_root.name}\\\n"
        + (f"  Failed URLs saved to {failed_path.name} -- retry with: sd failed.txt" if failed_urls else "")
    )


if __name__ == "__main__":
    main()
