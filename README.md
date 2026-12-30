# Social Downloader (`sd` / `social-dl`)

A cross-platform **yt-dlp** CLI for downloading Reels, videos, Shorts, audio, and channels from Facebook, Instagram, TikTok, X/Twitter, YouTube, LinkedIn and other sites. Handles cookies, skips files you already have, and recovers from offline or disconnected drives.

**Developed by Blessed Tanaka Saunyama** — [saunymabt.dev](https://saunymabt.dev)

---

## Install

Python 3.10+ is needed once. After that you run `sd` directly, without typing `python`.

One package works on **Windows, macOS and Linux** — no separate builds or repos:

```powershell
pip install git+https://github.com/blessedsaunyama/social-downloader.git
```

If `pip` is not on your PATH, use the interpreter explicitly:

| OS | Install command |
|---|---|
| Windows | `py -m pip install git+https://github.com/blessedsaunyama/social-downloader.git` |
| macOS / Linux | `python3 -m pip install git+https://github.com/blessedsaunyama/social-downloader.git` |

You can also install from a local clone with `pip install .`, or in an isolated environment with `pipx install git+https://github.com/blessedsaunyama/social-downloader.git`.

This installs **`sd`** (and the longer alias **`social-dl`**) on your PATH, plus `yt-dlp` automatically.

### Uninstall

| OS | Command |
|---|---|
| Windows | `py -m pip uninstall social-downloader` (or `& 'C:\Python314\python.exe' -m pip uninstall social-downloader`) |
| macOS / Linux | `python3 -m pip uninstall social-downloader` |

Uninstalling removes `sd` / `social-dl` only. Your links, cookies, `settings.txt` and downloaded videos stay. Delete `settings.txt` (`sd --settings-path`) to clear saved settings, or `sd --reset-settings --yes` to restore defaults. To remove any older Windows environment variables:

```powershell
reg delete "HKCU\Environment" /v SOCIAL_DL_HOME /f
reg delete "HKCU\Environment" /v SOCIAL_DL_OUT_MODE /f
reg delete "HKCU\Environment" /v SOCIAL_DL_DOWNLOADS /f
reg delete "HKCU\Environment" /v SOCIAL_DL_URLS /f
reg delete "HKCU\Environment" /v SOCIAL_DL_COOKIES /f
reg delete "HKCU\Environment" /v SOCIAL_DL_QUALITY /f
reg delete "HKCU\Environment" /v SOCIAL_DL_MIN_FREE_GIB /f
reg delete "HKCU\Environment" /v SOCIAL_DL_JS_RUNTIME /f
```

On macOS/Linux, delete the `export SOCIAL_DL_*` lines from `~/.bashrc` or `~/.zshrc`.

---

## Requirements

1. **Python 3.10 or newer**.
   - Check: `python --version` (Windows) or `python3 --version` (macOS/Linux).
   - Get it at [python.org/downloads](https://www.python.org/downloads/); on Windows tick **"Add python.exe to PATH"** during setup.
   - If Windows opens a new terminal and still says `sd` is not found, add your Python user Scripts folder to PATH. Find it with `py -c "import sysconfig; print(sysconfig.get_path('scripts'))"`.
2. **`yt-dlp`** (the download engine), installed automatically with `sd`.
   - Update anytime: `python -m pip install -U yt-dlp` (or `py -m pip install -U yt-dlp` / `python3 -m pip install -U yt-dlp`).
   - Verify: `python -m yt_dlp --version`
   - On Linux, reading browser cookies may also need `python3-keyring` and `python3-pycryptodome`.
3. **Cookies for login-gated sites** (optional but usually needed for Facebook, Instagram, TikTok, X): see [Cookies / login](#cookies--login-for-private-or-login-gated-content).
4. **Internet connection** (already-downloaded files can still be verified and skipped offline).
5. **Disk space** for the videos; `<downloads folder>/<site>/` is created automatically.

---

## Quick start

```powershell
sd                                              # download everything in urls.txt
sd https://www.facebook.com/reel/1234567890/    # download one pasted link
sd --urls                                       # open urls.txt to paste links and save
sd --settings                                   # open settings.txt in your editor
sd --edit-cookies                               # open the protected default cookies.txt
sd copy-collect                                 # copy Facebook Reels collector (collect.js) to clipboard
sd --show-paths                                 # see every folder and file in use
```

`sd` deduplicates links into `clean.txt`, checks each expected file on disk **before** downloading (name, size, format), saves videos to `<downloads folder>/<site>/`, remembers channel IDs in `archive.txt`, and prints `[ OK ] / [SKIP] / [FAIL]` plus a summary with the full output folder path.

Running from source also works: `python dl.py` (or `python3 -m social_dl.cli`).

---

## Folders, paths and settings

### Settings file (`settings.txt`) — one file for everything

All saved settings live in **one plain-text `settings.txt`** next to the protected default cookies file. You can open it in any editor, edit values by hand, or delete the file to reset everything to defaults.

| OS | Settings file |
|---|---|
| Windows | `%APPDATA%\Social Downloader\settings.txt` (usually `C:\Users\<you>\AppData\Roaming\Social Downloader\settings.txt`) |
| macOS / Linux | `~/.config/social-downloader/settings.txt` (`$XDG_CONFIG_HOME/social-downloader/settings.txt` if set) |

```powershell
sd --settings          # open settings.txt in Notepad / mousepad / kate / TextEdit
sd --open-settings     # alias
sd --edit-settings     # alias
sd --settings-path     # print the exact path
sd --show-settings     # print the file contents in the terminal
sd --reset-settings    # restore defaults (asks first; add --yes to skip)
```

Every `--set-*` command updates a line in this same `settings.txt` (no separate registry/shell files). Command-line flags (e.g. `-q 1080`, `--out D:\Videos`) always override `settings.txt` for that single run.

**Every setting is included with a comment and an example value.** All lines start with `#` so that a fresh install uses built-in defaults until you **uncomment to use** the ones you want (remove the `# ` at the start of the line, set a value, save, run `sd`). Any `--set-*` command uncomments and updates the matching line for you automatically. A copy of this template is also shipped as `settings.example.txt` (in the repo and in the installed package).

Full contents of the default `settings.txt`:

```ini
# =====================================================================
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
#   Paths use \ on Windows and / on macOS/Linux. Quotes are optional.
#
# QUICK EXAMPLES (uncomment the lines you want):
#   SOCIAL_DL_QUALITY=480
#   SOCIAL_DL_OUT_MODE=current
#   SOCIAL_DL_DOWNLOADS=D:\Videos
#   SOCIAL_DL_COOKIES=D:\cookies.txt
# =====================================================================

# --- Folders and input ---
# Data folder: urls.txt, clean.txt, failed.txt, archive.txt, listed.txt, local cookies.txt / cookies/
# SOCIAL_DL_HOME=C:\path\to\data-folder
# Download root mode: default (<user>/Videos/Social Downloader) or current (folder where sd is run)
# SOCIAL_DL_OUT_MODE=default
# Custom downloads root (videos go in <root>/<site>/; -o / --out overrides for one run)
# SOCIAL_DL_DOWNLOADS=C:\path\to\Videos
# Fixed urls.txt path (open with sd --urls; blank = local urls.txt or <data folder>/urls.txt)
# SOCIAL_DL_URLS=C:\path\to\urls.txt

# --- Cookies and editor ---
# Exact cookies.txt path (blank = best match per site from local + protected default, then browser)
# SOCIAL_DL_COOKIES=C:\path\to\cookies.txt
# Editor for sd --settings, sd --urls and sd --edit-cookies (notepad, mousepad, kate, nano, ...)
# SOCIAL_DL_EDITOR=notepad
# Browser cookies fallback: chrome, edge, firefox, brave, safari, none
# SOCIAL_DL_BROWSER=chrome
# JS runtime for YouTube bot challenges: auto (deno/node/bun), deno, node, none
# SOCIAL_DL_JS_RUNTIME=auto

# --- Download behavior ---
# Max video height in pixels (default: 720; 'best' or 0 = no cap)
# SOCIAL_DL_QUALITY=720
# Low disk space warning threshold in GiB (default: 5; 0 disables)
# SOCIAL_DL_MIN_FREE_GIB=5
# Max items per channel/playlist (blank = unlimited)
# SOCIAL_DL_LIMIT=20
# Only items uploaded on/after YYYYMMDD (blank = all dates)
# SOCIAL_DL_AFTER=20260101
# Audio only as MP3 (true / false)
# SOCIAL_DL_AUDIO=false
# Force output subfolder name (blank = auto-detect from URL: youtube, facebook, x, ...)
# SOCIAL_DL_SITE=youtube
# File for sd --list results (blank = listed.txt in the data folder)
# SOCIAL_DL_LIST_FILE=channels.txt
```

> Tip: lines starting with `#` are ignored. To activate one, uncomment it (remove `# `) and save. Comment it again or delete the line to go back to the built-in default. On older `settings.txt` files, new keys are appended as comments automatically without touching your saved values.

**Individual `--set-*` commands** (all write into `settings.txt`):

| Command | Key in `settings.txt` |
|---|---|
| `sd --set-home PATH` | `SOCIAL_DL_HOME` |
| `sd --set-out-mode default\|current` | `SOCIAL_DL_OUT_MODE` |
| `sd --set-out PATH` | `SOCIAL_DL_DOWNLOADS` (also sets mode to `default`) |
| `sd --set-urls PATH` | `SOCIAL_DL_URLS` |
| `sd --set-cookies PATH` | `SOCIAL_DL_COOKIES` |
| `sd --set-editor CMD` | `SOCIAL_DL_EDITOR` |
| `sd --set-quality HEIGHT` | `SOCIAL_DL_QUALITY` |
| `sd --set-min-free GIB` | `SOCIAL_DL_MIN_FREE_GIB` |
| `sd --set-limit N` | `SOCIAL_DL_LIMIT` |
| `sd --set-after YYYYMMDD` | `SOCIAL_DL_AFTER` |
| `sd --set-browser NAME` | `SOCIAL_DL_BROWSER` |
| `sd --set-js-runtime NAME` | `SOCIAL_DL_JS_RUNTIME` |
| `sd --set-audio true\|false` | `SOCIAL_DL_AUDIO` |

Settings from `settings.txt` override inherited system environment variables of the same name, so editing the file takes effect immediately — no terminal restart needed. System env vars still work as a fallback if you prefer them.

### Protected default cookies file (safe from accidental deletion)

A default `cookies.txt` is kept in a per-user app config folder, away from your projects, desktop and downloads:

| OS | Protected default cookies file |
|---|---|
| Windows | `%APPDATA%\Social Downloader\cookies.txt` (usually `C:\Users\<you>\AppData\Roaming\Social Downloader\cookies.txt`) |
| macOS / Linux | `~/.config/social-downloader/cookies.txt` (`$XDG_CONFIG_HOME/social-downloader/cookies.txt` if set) |

It is created automatically with a comment header the first time you run any `sd` command. Paste your exported cookies into it once and every later run uses it — no need to copy `cookies.txt` into each project folder.

**Cookie precedence (explicit path wins; otherwise best match per site):**

| Priority | Source | How to set it |
|---|---|---|
| 1 | `--cookies PATH` (one-off exact file) | `sd --cookies D:\cookies.txt` |
| 2 | `SOCIAL_DL_COOKIES` (saved exact file) | `sd --set-cookies D:\cookies.txt` |
| 3 | Best-scoring cookie file for the **target site** among: `<data folder>/cookies/<site>.txt`, `<data folder>/cookies.txt`, protected default `cookies/<site>.txt`, protected default `cookies.txt` | `sd --edit-cookies`, `sd --install-cookies PATH`, or put per-site exports in `cookies/` |
| 4 | Browser cookies | `-b chrome` (default), `-b edge`, `-b firefox`, ... |
| — | No cookies | `--no-cookies` (or `--list`, which never uses cookies) |

Each candidate in priority 3 is scored using the target site's domains (for example `youtube.com`, `youtu.be`, `google.com`) and logged-in session cookie names (`SID`, `LOGIN_INFO`, `c_user`, `xs`, `sessionid`, ...). The highest score wins; the listed order breaks ties. This means a Facebook-only `cookies.txt` in your data folder will **not** override full logged-in YouTube cookies in the protected default, and vice versa. A file with no cookie lines is ignored, and `sd --show-paths` prints the active source(s).

> 💡 **YouTube "Sign in to confirm you're not a bot":** use logged-in YouTube cookies (not visitor/guest cookies) in the protected default or a site-specific `cookies/youtube.txt`, and leave `SOCIAL_DL_COOKIES` unset so per-site matching works. See [JS challenges](#youtube-js-challenges--bot-checks) if yt-dlp also needs a JS runtime.

### Data folder, downloads folder and `urls.txt`

The program is installed once; folders are resolved in this order every time you run `sd`.

**Data folder** (holds `urls.txt`, `cookies.txt`, `cookies/`, `archive.txt`, `clean.txt`, `listed.txt`, `failed.txt`):

| Priority | Source |
|---|---|
| 1 | `--home PATH` — one-off override |
| 2 | Current folder, **if it has `urls.txt`, `cookies.txt`, or `cookies/`** |
| 3 | `SOCIAL_DL_HOME` — saved default in `settings.txt` |
| 4 | Current folder — creates a fresh `urls.txt` |

Generated files (`clean.txt`, `archive.txt`, `failed.txt`, `listed.txt`) do **not** count as local data, so running `sd` in an empty folder won't replace your saved default. Windows' built-in `%USERPROFILE%\Cookies` folder is also ignored (only real user `urls.txt`, `cookies.txt`, or `.txt` files inside `cookies/` count).

**What is `HOME` (`SOCIAL_DL_HOME`) for?** It is the **data / working folder** — NOT the video folder. `sd` keeps its state there so it can deduplicate links, skip files you already have, and remember failures across runs:

| File / folder in `HOME` | Why it exists |
|---|---|
| `urls.txt` | Default list of links (open with `sd --urls`) |
| `clean.txt` | Auto-generated deduplicated link list for the current run |
| `archive.txt` | Auto-generated IDs of downloaded items (used to skip them next time) |
| `failed.txt` | Auto-generated list of failed links (`sd failed.txt` retries them) |
| `listed.txt` | Default output of `--list` (unless `--list-file` is used) |
| `cookies.txt`, `cookies/<site>.txt` | Optional local cookie exports (best match per site against the protected default) |

Commands: `sd --set-home PATH` saves it in `settings.txt`, `sd --home PATH` overrides it for one run, `sd --open-home` opens it in your file manager, and `sd --show-paths` prints it as `Data folder:`. Note that a **current folder containing `urls.txt`, `cookies.txt`, or `cookies/` still wins** over `SOCIAL_DL_HOME`; if you never want that, set `SOCIAL_DL_URLS` and `SOCIAL_DL_COOKIES` to fixed paths in `settings.txt`.

Videos are controlled separately by `SOCIAL_DL_OUT_MODE` / `SOCIAL_DL_DOWNLOADS` / `-o` (see below), settings by `settings.txt`, and protected default cookies by `%APPDATA%\Social Downloader\cookies.txt` / `~/.config/social-downloader/cookies.txt`.

**Downloads root** — videos always go into `<downloads root>/<site>/` (auto subfolders like `youtube/`, `facebook/`, `x/`, `linkedin/`, `tiktok/`, `instagram/`, `vimeo/`, `reddit/`, `twitch/`, `threads/`, `pinterest/`):

| Priority | Source | Where videos land |
|---|---|---|
| 1 | `-o PATH` / `--out PATH` — one-off override | `<PATH>/<site>/` |
| 2 | `--out-mode current` (one run) or `SOCIAL_DL_OUT_MODE=current` in `settings.txt` | `<folder where you ran sd>/<site>/` |
| 3 | `SOCIAL_DL_DOWNLOADS` — saved custom path in `settings.txt` | `<PATH>/<site>/` |
| 4 | Built-in default (`SOCIAL_DL_OUT_MODE=default`) | `<user>/Videos/<app name>/<site>/` |

Built-in default download roots (nothing to configure):

| OS | Built-in downloads root |
|---|---|
| Windows | `C:\Users\<you>\Videos\Social Downloader\<site>\` |
| macOS / Linux | `~/Videos/social-downloader/<site>/` |

So with no flags and blank `SOCIAL_DL_DOWNLOADS`, every run saves to `C:\Users\<you>\Videos\Social Downloader\youtube\`, `...\facebook\`, `...\x\`, etc. Set `SOCIAL_DL_OUT_MODE=current` (`sd --set-out-mode current`) if you want the folder where you launched `sd` instead — subfolders are still created. `-o` / `--out` always wins for that one run. Setting `sd --set-out PATH` saves your custom path and switches mode back to `default` automatically.

**`urls.txt` (default input):** with no links on the command line, `sd` always reads `urls.txt` from the resolved data folder (or from `SOCIAL_DL_URLS` if you set a fixed path — see below). Passing links or a file as a parameter overrides it for that run:

```powershell
sd --urls                  # open urls.txt in Notepad / mousepad / kate / TextEdit (creates it if missing)
sd --urls-path             # print the exact urls.txt path in use
sd                         # download every link in that urls.txt
sd https://... https://... # one-off links, ignores urls.txt for this run
sd my_links.txt            # one-off links file, ignores urls.txt for this run
sd --urls-file D:\my\list.txt   # one-off exact urls.txt path
sd --set-urls "D:\reels\urls.txt"  # make a fixed urls.txt path that never depends on current folder
```

A newly created `urls.txt` is a **comment-driven template** with instructions and example links for every major site. Every example line starts with `#` (ignored by `sd`), so nothing is downloaded by accident — **uncomment to use** any example, or paste your own links underneath. The same template is shipped as `urls.example.txt` (in the repo and in the installed package).

Setting `SOCIAL_DL_URLS` in `settings.txt` means `sd --urls`, `sd --urls-path`, and plain `sd` all use that exact file from **any** folder or drive — no reliance on the current folder.

Set permanent defaults once (all saved into `settings.txt`, effective immediately):

**Windows (PowerShell):**
```powershell
sd --set-out-mode default
sd --set-out  "C:\Users\sauny\Videos\Social Downloader"
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels"
sd --set-urls "C:\Users\sauny\Documents\Code\scripts\reels\urls.txt"
sd --set-cookies "C:\Users\sauny\AppData\Roaming\Social Downloader\cookies.txt"
```
**macOS / Linux:**
```bash
sd --set-out-mode default
sd --set-out  "$HOME/Videos/social-downloader"
sd --set-home "$HOME/reels-data"
sd --set-urls "$HOME/reels-data/urls.txt"
sd --set-cookies "$HOME/.config/social-downloader/cookies.txt"
```
All `--set-*` commands save directly into `settings.txt` in the protected config folder (`sd --settings`); you can also edit those lines by hand. Run `sd --show-paths` to see every resolved path and the active download root mode.

Old-style environment variables still work as a fallback if you set them manually (non-blank `settings.txt` lines override them):

| OS | Manual command |
|---|---|
| Windows (PowerShell) | `setx SOCIAL_DL_HOME "C:\Users\sauny\Documents\Code\scripts\reels"` |
| Windows (PowerShell) | `setx SOCIAL_DL_OUT_MODE "default"` (or `"current"`) |
| Windows (PowerShell) | `setx SOCIAL_DL_DOWNLOADS "C:\Users\sauny\Videos\Social Downloader"` |
| Windows (PowerShell) | `setx SOCIAL_DL_URLS "C:\Users\sauny\Documents\Code\scripts\reels\urls.txt"` |
| Windows (PowerShell) | `setx SOCIAL_DL_COOKIES "C:\Users\sauny\AppData\Roaming\Social Downloader\cookies.txt"` |
| Windows (PowerShell) | `setx SOCIAL_DL_JS_RUNTIME "auto"` (or `"node"`, `"none"`) |
| macOS / Linux | `export SOCIAL_DL_HOME="$HOME/reels-data"` |
| macOS / Linux | `export SOCIAL_DL_OUT_MODE="default"` (or `"current"`) |
| macOS / Linux | `export SOCIAL_DL_DOWNLOADS="$HOME/Videos/social-downloader"` |
| macOS / Linux | `export SOCIAL_DL_URLS="$HOME/reels-data/urls.txt"` |
| macOS / Linux | `export SOCIAL_DL_COOKIES="$HOME/.config/social-downloader/cookies.txt"` |
| macOS / Linux | `export SOCIAL_DL_JS_RUNTIME="auto"` (or `"node"`, `"none"`) |

Paths are handled by Python's `pathlib`, so `\` on Windows and `/` on macOS/Linux both work.

---

## Complete command reference

Flags start with `-` or `--` and can appear **before, between, or after** links. Every option below is implemented; nothing is omitted.

### All options in one table

| Option | Default | What it does | Example |
|---|---|---|---|
| `URL_OR_FILE ...` | `urls.txt` | Direct link(s), channel/profile URL(s), or text file(s) of links; also accepts the shortcuts `copy-collect` and `collect` | `sd https://www.facebook.com/reel/123/ my_links.txt` |
| `-h`, `--help` | — | Print full help and examples and exit | `sd -h` |
| `--version` | — | Print version, author and website and exit | `sd --version` |
| `--settings`, `--edit-settings`, `--open-settings` | — | Open `settings.txt` in an editor and exit | `sd --settings` |
| `--settings-path` | — | Print the `settings.txt` path and exit | `sd --settings-path` |
| `--show-settings` | — | Print the contents of `settings.txt` and exit | `sd --show-settings` |
| `--reset-settings` | — | Restore default `settings.txt` (asks first, or `--yes`) | `sd --reset-settings --yes` |
| `--urls`, `--edit-urls`, `--open-urls` | — | Open `urls.txt` in an editor to paste links (creates it if missing) and exit | `sd --urls` |
| `--urls-path` | — | Print the exact `urls.txt` path in use and exit | `sd --urls-path` |
| `--urls-file PATH` | `SOCIAL_DL_URLS` or data folder | Use this exact `urls.txt` path for one run | `sd --urls-file D:\links.txt` |
| `--set-urls PATH` | — | Save a fixed `urls.txt` path into `settings.txt` and exit | `sd --set-urls D:\reels\urls.txt` |
| `-l`, `--limit N` | unlimited (or `SOCIAL_DL_LIMIT`) | Max items per channel/playlist (`--playlist-end N`) | `sd -l 20 https://www.youtube.com/@Channel/videos` |
| `--after YYYYMMDD` | none (or `SOCIAL_DL_AFTER`) | Only items uploaded on/after that date (`--dateafter`) | `sd --after 20260101 https://www.youtube.com/@Channel/videos` |
| `-q`, `--quality HEIGHT` | `720` (or `SOCIAL_DL_QUALITY`) | Max video height in pixels; picks the highest available **≤ HEIGHT** (so if 720p isn't available, picks the highest lower quality); `best` / `0` = no cap | `sd -q 1080` · `sd --quality best` |
| `--set-quality HEIGHT` | — | Save default max height into `settings.txt` and exit | `sd --set-quality 480` |
| `--min-free GIB` | `5` (or `SOCIAL_DL_MIN_FREE_GIB`) | Free-space warning threshold; when below it, asks for a new output folder / pause / continue / quit; `0` disables | `sd --min-free 10` · `sd --min-free 0` |
| `--set-min-free GIB` | — | Save low-space threshold into `settings.txt` and exit | `sd --set-min-free 2.5` |
| `--set-limit N` | — | Save max items per channel into `settings.txt` and exit | `sd --set-limit 20` |
| `--set-after YYYYMMDD` | — | Save upload-date filter into `settings.txt` and exit | `sd --set-after 20260101` |
| `--set-browser NAME` | `chrome` | Save default browser for cookies into `settings.txt` and exit | `sd --set-browser firefox` |
| `--js-runtime NAME` | `auto` (`SOCIAL_DL_JS_RUNTIME`) | JS runtime for YouTube JS/bot challenges for this run: `auto`, `deno`, `node`, `bun`, `quickjs`, `qjs`, `none` | `sd --js-runtime node https://youtu.be/ID` |
| `--set-js-runtime NAME` | — | Save default JS runtime into `settings.txt` and exit | `sd --set-js-runtime auto` |
| `--set-audio true\|false` | `false` | Save audio-only MP3 default into `settings.txt` and exit | `sd --set-audio true` |
| `--set-editor CMD` | auto | Save default editor into `settings.txt` and exit | `sd --set-editor "code --wait"` |
| `--audio` | off (or `SOCIAL_DL_AUDIO`) | Extract audio only as MP3 (`-x --audio-format mp3`) | `sd --audio https://www.youtube.com/watch?v=ID` |
| `--list` | off | List channel items (`title \| id \| url`), print them and **append** to `listed.txt`; downloads nothing and uses no cookies | `sd --list https://www.youtube.com/@Channel/videos` |
| `--list-file PATH` | `<data folder>/listed.txt` (or `SOCIAL_DL_LIST_FILE`) | Change where `--list` appends its results | `sd --list --list-file channels.txt <channel URL>` |
| `-s`, `--site NAME` | auto from URL (or `SOCIAL_DL_SITE`) | Force the subfolder name under the downloads folder | `sd -s sermons https://youtube.com/@Channel/videos` |
| `--home PATH` | local data or `SOCIAL_DL_HOME` | One-off data folder override | `sd --home D:\reels-data` |
| `-o`, `--out PATH` | `SOCIAL_DL_OUT_MODE` / built-in root | One-off downloads folder override (wins over mode and saved paths) | `sd --out D:\Videos` |
| `--out-mode default\|current` | `default` (`SOCIAL_DL_OUT_MODE`) | Download root for one run: `<user>/Videos/<app>` or current folder; `-o` still overrides | `sd --out-mode current` |
| `--set-out-mode default\|current` | `default` | Save download root mode into `settings.txt` and exit | `sd --set-out-mode current` |
| `--set-home PATH` | — | Save data folder into `settings.txt` and exit | `sd --set-home D:\reels-data` |
| `--set-out PATH` | — | Save custom downloads root into `settings.txt` (sets mode to `default`) and exit | `sd --set-out D:\Videos` |
| `--show-paths`, `--paths` | — | Print all resolved folders and files and exit | `sd --show-paths` |
| `--open-home` | — | Open the data folder in Explorer / Finder / file manager and exit | `sd --open-home` |
| `--open-out` | — | Open the downloads folder in Explorer / Finder / file manager and exit | `sd --open-out` |
| `--cookies`, `--cookies-file PATH` | cookie precedence above | Use this exact `cookies.txt` for every link (one-off override) | `sd --cookies D:\cookies.txt` |
| `--set-cookies PATH` | — | Save exact cookie path into `settings.txt` and exit | `sd --set-cookies D:\cookies.txt` |
| `--cookies-path` | — | Print the protected default `cookies.txt` path and exit | `sd --cookies-path` |
| `--edit-cookies`, `--open-cookies` | — | Open the protected default `cookies.txt` in an editor and exit | `sd --edit-cookies` |
| `--install-cookies`, `--save-cookies PATH` | — | Copy an exported `cookies.txt` into the protected default (backs up the old one) and exit | `sd --install-cookies C:\Downloads\cookies.txt` |
| `--reset-cookies` | — | Clear the protected default `cookies.txt` back to the blank template | `sd --reset-cookies --yes` |
| `--editor CMD` | Notepad / mousepad / kate / TextEdit | Editor command for `--edit-cookies`, `--urls`, `--settings`, or set `SOCIAL_DL_EDITOR` | `sd --editor "code --wait" --edit-cookies` |
| `--yes` | off | Answer yes to confirmation prompts (e.g. `--reset-cookies --yes`) | `sd --reset-cookies --yes` |
| `-b`, `--browser NAME` | `chrome` (or `SOCIAL_DL_BROWSER`) | Browser for cookies: `chrome`, `edge`, `firefox`, `brave`, `safari`, or `none` | `sd -b edge https://x.com/user/status/123/` |
| `--no-cookies` | off | Ignore all cookie files and browser cookies | `sd --no-cookies https://www.youtube.com/watch?v=ID` |
| `--collector`, `--collect` | — | Print the Facebook Reels browser console collector (`collect.js`) in the terminal and exit (also `sd collect`) | `sd collect` |
| `--copy-collect`, `--copy-collector`, `--clip-collect` | — | Copy `collect.js` to the system clipboard and exit (also `sd copy-collect`); never opens it for editing | `sd copy-collect` |

### Downloading and input

```powershell
# Default: everything in urls.txt
sd

# One or several pasted links (spaces)
sd https://www.facebook.com/reel/1234567890/
sd https://www.facebook.com/reel/1234567890/ https://x.com/user/status/987654321/

# Messy paste in quotes (commas, quotes, multiple links per line)
sd "'https://www.facebook.com/reel/123/', https://www.youtube.com/watch?v=abc123"

# Retry only previously failed links, or any other text file of links
sd failed.txt
sd my_batch.txt

# Limit a channel, or only recent uploads
sd -l 20 https://www.youtube.com/@SomeChannel/videos
sd -l 30 --after 20260101 https://www.youtube.com/@SomeChannel/shorts
sd --after 20260101 https://www.tiktok.com/@creator

# Audio only (MP3)
sd --audio https://www.youtube.com/watch?v=VIDEO_ID

# Video quality: 720p max by default, or any height (highest available <= HEIGHT)
sd -q 720                 # default: best 720p or lower
sd --quality 1080         # up to 1080p
sd --quality 480          # smaller files, up to 480p
sd --quality best         # no cap, highest available
sd --set-quality 720      # save as permanent default

# Low-space threshold (5 GiB by default) and one-off overrides
sd --min-free 10          # warn when under 10 GiB free
sd --min-free 0           # disable low-space prompts
sd --set-min-free 2.5     # save as permanent default

# Force a subfolder name instead of the auto-detected site name
sd -s sermons https://youtube.com/@SomeChannel/videos
```

### Command combinations (real workflows)

Flags can be mixed freely **before, between, or after** links; `parse_intermixed_args` handles any order. Multiple `--set-*` commands can also be saved in a single line.

```powershell
# 1) One-time full setup in a single command (all saved into settings.txt)
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels" `
   --set-urls "C:\Users\sauny\Documents\Code\scripts\reels\urls.txt" `
   --set-out-mode default `
   --set-out "C:\Users\sauny\Videos\Social Downloader" `
   --set-quality 720 --set-min-free 5 --set-limit 20 --set-browser chrome

# 2) Open urls.txt, paste links, save, close editor, then download default list
sd --urls
sd

# 3) One-off private-channel run: custom cookies, 480p, max 10 items, since 20260101,
#    save under D:\Videos\sermons\, warn under 3 GiB free
sd -q 480 -l 10 --after 20260101 -o "D:\Videos" -s sermons --min-free 3 `
   --cookies "C:\Users\sauny\Downloads\cookies.txt" `
   https://www.youtube.com/@SomeChannel/videos

# 4) Use current folder as download root for just this run, with custom urls file
sd --out-mode current --urls-file "D:\links\batch.txt" -q 1080 --min-free 0

# 5) Explicit HOME + downloads root + no cookies (public YouTube playlist, MP3 audio)
sd --home "D:\reels-data" -o "E:\Music" --audio --no-cookies -b none `
   https://www.youtube.com/playlist?list=PL123456789

# 6) List a channel into a custom file, then download only those links at 720p
sd --list --list-file "D:\reels-data\my-channel.txt" https://www.youtube.com/@SomeChannel/videos
sd --home "D:\reels-data" -q 720 "D:\reels-data\my-channel.txt"

# 7) Retry failed links with a different browser's cookie fallback and higher threshold
sd failed.txt -b edge --min-free 10 --after 20260101

# 8) Inspect everything, then open the settings / data / downloads folders
sd --show-paths
sd --show-settings
sd --settings
sd --urls
sd --open-home
sd --open-out

# 9) Non-interactive reset / cookie setup (--yes skips confirmation prompts)
sd --reset-settings --yes
sd --install-cookies "C:\Users\sauny\Downloads\cookies.txt"
sd --reset-cookies --yes

# 10) Facebook Reels tab -> copy collector to clipboard -> paste in DevTools Console ->
#     paste collected links into urls.txt -> download
sd copy-collect
sd --urls
sd
```

macOS / Linux equivalents use `/` paths, e.g.:

```bash
sd --set-home "$HOME/reels-data" --set-urls "$HOME/reels-data/urls.txt" \
   --set-out-mode current --set-quality 480 --set-min-free 2.5
sd --out "$HOME/Videos/social-downloader" --cookies "$HOME/.config/social-downloader/cookies.txt" \
   -l 20 --after 20260101 https://www.youtube.com/@SomeChannel/videos
```

### Video quality (720p default, adjustable)

By default, `sd` downloads the best format **at or below 720p** (`bv*[height<=720]+ba/b[height<=720]/best[height<=720]/best`), balancing space and sharpness. If 720p isn't offered, yt-dlp automatically picks the **highest quality below 720p** available for that video — never something larger than 720 unless you ask for it.

Change it per run with `-q HEIGHT` / `--quality HEIGHT` (any pixel height, e.g. `360`, `480`, `720`, `1080`, `1440`, `2160`), or permanently with `sd --set-quality HEIGHT` (sets `SOCIAL_DL_QUALITY`). Use `--quality best` (or `0`) to let yt-dlp pick the highest available with no cap. `--audio` ignores the height cap because it extracts MP3 only, and `--list` doesn't use it. The banner prints the active `Quality:` setting, and the skip/verification check uses the same quality so 720p files aren't misread as incomplete.

### Folder commands

```powershell
# See every resolved path before doing anything
sd --show-paths

# Open the folders in your file manager
sd --open-home
sd --open-out

# One-off overrides (do not change saved defaults)
sd --home D:\reels-data --out D:\Videos
sd --home D:\reels-data --out "G:\My Drive\Downloads" https://www.facebook.com/reel/123/

# Permanent defaults (saved in settings.txt, effective immediately)
sd --set-out-mode default
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels"
sd --set-out  "C:\Users\sauny\Videos\Social Downloader"
sd --set-urls "C:\Users\sauny\Documents\Code\scripts\reels\urls.txt"
```

### Settings commands

```powershell
sd --settings                    # open settings.txt in your editor
sd --settings-path               # print where settings.txt lives
sd --show-settings               # print settings.txt in the terminal
sd --reset-settings              # restore defaults (asks first)
sd --reset-settings --yes        # restore defaults without asking

# Open urls.txt to paste links and save
sd --urls                        # open urls.txt in Notepad / mousepad / kate / TextEdit
sd --urls-path                   # print its exact path

# Individual settings (all saved into settings.txt)
sd --set-out-mode default        # default = Videos/<app>; 'current' = folder where sd is run
sd --set-quality 720
sd --set-min-free 5
sd --set-limit 20
sd --set-after 20260101
sd --set-browser chrome
sd --set-js-runtime auto
sd --set-audio false
sd --set-editor "notepad"
sd --set-cookies "C:\Users\sauny\AppData\Roaming\Social Downloader\cookies.txt"
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels"
sd --set-out  "C:\Users\sauny\Videos\Social Downloader"
sd --set-urls "C:\Users\sauny\Documents\Code\scripts\reels\urls.txt"
```

### Low disk space — switch drive, pause, or continue

By default, if the downloads drive has **less than 5 GiB free** (checked before the run, before each item, and when a download fails), `sd` stops and asks:

```text
================================================================
Low disk space on the downloads drive!
  Current folder: C:\Users\sauny\Videos\Social Downloader
  Free space:     1.2 GB (warning below 5 GiB)

Paste a new downloads folder path for the remaining items (e.g. G:\Videos),
type 'p' to pause, press Enter to continue anyway, or 'q' to quit.
================================================================
  [new folder / p = pause / Enter = continue anyway / q = quit]
```

| You type | What happens |
|---|---|
| A folder path (e.g. `G:\Videos` or `"G:\My Drive\Downloads"`) | Creates the folder if needed, checks free space, and **sends the next item and all remaining items** there (`<folder>/<site>/`). If the failure came from a download, that item is retried in the new folder. It then asks `Save as the permanent downloads folder? [y/N]` so future runs use it too. |
| `p` (pause) | Pauses so you can free space or plug in another drive. Then press **Enter** to resume on the current drive, **paste a new path** to redirect the remaining items, or **`q`** to quit. |
| `Enter` | Continues on the current drive and stops repeating the low-space prompt for this run. |
| `q` | Quits cleanly; already-downloaded files stay, and `failed.txt` records any failed URLs. |

You can also **type a new folder path between items** at any time in an interactive terminal — before the next download starts, `sd` reads it and redirects the remaining items there (or `p` to pause, `q` to quit). This works even if space isn't low yet.

Change the threshold with `--min-free GIB` (decimals allowed, e.g. `2.5`, `10`), save permanently with `sd --set-min-free GIB` (sets `SOCIAL_DL_MIN_FREE_GIB`), or turn the check off with `--min-free 0`. `sd --show-paths` shows current free space, the threshold and the active quality.

### Cookie commands

```powershell
# Where is the protected default cookies.txt?
sd --cookies-path

# Open it in an editor, paste cookies, save, then just run sd
sd --edit-cookies
sd --open-cookies                         # alias

# Force a specific editor (or set SOCIAL_DL_EDITOR once)
sd --edit-cookies --editor "notepad"
sd --edit-cookies --editor "mousepad"
sd --edit-cookies --editor "code --wait"
sd --edit-cookies --editor "nano"

# Copy an exported cookies.txt straight into the protected default
sd --install-cookies "C:\Users\sauny\Downloads\cookies.txt"
sd --save-cookies    "C:\Users\sauny\Downloads\cookies.txt"        # alias

# Use an exact cookies.txt for just this run (wins over local and default)
sd --cookies "D:\cookies.txt"
sd --cookies-file "D:\cookies.txt"                                  # alias

# Save an exact cookie path permanently (sets SOCIAL_DL_COOKIES)
sd --set-cookies "D:\cookies.txt"

# Clear the protected default cookies (asks first unless --yes is given)
sd --reset-cookies
sd --reset-cookies --yes

# Browser cookies instead of a file, or no cookies at all
sd -b chrome https://x.com/user/status/123/
sd -b edge https://x.com/user/status/123/
sd -b firefox https://www.instagram.com/p/ABC/
sd -b none https://www.youtube.com/watch?v=ID
sd --no-cookies https://www.youtube.com/watch?v=ID
```

**Editor used by `--edit-cookies`:**

| OS | Automatic choice | Manual command (if you prefer) |
|---|---|---|
| Windows | `notepad.exe` | `notepad "%APPDATA%\Social Downloader\cookies.txt"` |
| Linux (XFCE) | `mousepad` | `mousepad ~/.config/social-downloader/cookies.txt` |
| Linux (KDE) | `kate` | `kate ~/.config/social-downloader/cookies.txt` |
| Linux (other) | `gedit`, `kwrite`, `xed`, `pluma`, `leafpad`, `xdg-open`, then `nano` / `vim` / `vi` | `nano ~/.config/social-downloader/cookies.txt` |
| macOS | `open -t` (TextEdit), then `nano` / `vim` / `vi` | `open -t ~/.config/social-downloader/cookies.txt` |

`--editor CMD` and the `SOCIAL_DL_EDITOR` environment variable override the automatic choice.

### YouTube JS challenges / bot checks

Recent YouTube extractions need both **logged-in cookies** and a **JavaScript runtime** so yt-dlp can solve its proof-of-origin / `n` challenges. `sd` enables this automatically:

| Setting | Default | Behavior |
|---|---|---|
| `SOCIAL_DL_JS_RUNTIME=auto` (or `--js-runtime auto`) | `auto` | Auto-detects `deno`, then `node`, `bun`, `quickjs`, `qjs` in `PATH`, and passes `--js-runtimes <name> --remote-components ejs:github` to yt-dlp (the solver script is downloaded from GitHub once and cached). |
| `SOCIAL_DL_JS_RUNTIME=node` (or `--js-runtime node`) | — | Force a specific runtime. |
| `SOCIAL_DL_JS_RUNTIME=none` (or `--js-runtime none`, `sd --set-js-runtime none`) | — | Disable the JS solver. |

`sd --show-paths` prints the active `JS runtime:` (`off` if none found or disabled). If you see `No supported JavaScript runtime could be found` or `Sign in to confirm you're not a bot`:

1. Make sure `SOCIAL_DL_COOKIES` is **not** pointing at a guest/other-site cookie file (comment it out in `settings.txt` so best-match per site can pick your logged-in YouTube cookies).
2. Export fresh **logged-in** YouTube cookies (with `SID`, `LOGIN_INFO`, `HSID`, `SSID`, ...) and install them with `sd --install-cookies PATH` or put them in `<data folder>/cookies/youtube.txt`.
3. Install a JS runtime (e.g. [Node.js](https://nodejs.org/) or [Deno](https://deno.com/)) or select one with `sd --set-js-runtime node`, then retry the URL.

### Listing channels (`--list`)

```powershell
sd --list https://www.youtube.com/@SomeChannel/videos
sd --list --list-file channels.txt https://www.youtube.com/@SomeChannel/videos
sd listed.txt
```

`--list` prints `title | id | url` and **appends** the results to `listed.txt` in your data folder (or `--list-file PATH`). Nothing is downloaded, no cookies are used, and no `downloads` folder is created. Then `sd listed.txt` downloads the video links from that file.

### Help, version and collector (`collect.js`)

```powershell
sd --help
sd --version

# Copy the Facebook Reels browser console collector straight to your clipboard
sd copy-collect                         # simple command (also: sd --copy-collect, --copy-collector, --clip-collect)

# Or print the exact same script in the terminal to select/copy manually
sd collect                              # simple command (also: sd --collector, --collect)
```

`copy-collect` uses Windows `clip`, macOS `pbcopy`, or Linux `wl-copy` / `xclip` / `xsel` (with a `tkinter` fallback). It **never opens `collect.js` in an editor**, so the file cannot be edited by mistake. The collector itself is bundled inside the installed package — you don't need the source folder to use it.

---

## Cookies / login (for private or login-gated content)

Most social sites require a logged-in session. The easiest long-term setup is the protected default `cookies.txt`:

### Option A — Cookie export extension + protected default (recommended)

Install **Get cookies.txt LOCALLY** (free, open source, exports the standard Netscape `cookies.txt` format that `yt-dlp` expects):

- **Chrome:** [Get cookies.txt LOCALLY (Chrome Store)](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc?hl=en)
- **Microsoft Edge:** [Get cookies.txt LOCALLY (Edge Add-ons)](https://microsoftedge.microsoft.com/addons/detail/get-cookiestxt-locally-/pkfhjbingbjbnbgaddjphpapocegddbo)
- **Firefox:** search *"Get cookies.txt LOCALLY"* in Firefox Add-ons.

Then:

1. Install the extension and **log in** to the site (e.g. `facebook.com`).
2. Click the extension icon → **Export** (or **Copy cookies.txt**).
3. Either:
   - **Paste it:** run `sd --edit-cookies`, paste the exported text below the comment lines, save and close. Now plain `sd` uses it every time.
   - **Or copy the file:** run `sd --install-cookies "C:\path\to\downloaded\cookies.txt"` — this saves it to the protected default and backs up your old one.
   - **Or use it once:** `sd --cookies "C:\path\to\downloaded\cookies.txt"`.
4. Run `sd`. The banner shows the cookie source, and `check_cookies` warns if cookies are expired.
5. If downloads later fail with login/auth errors, export fresh cookies (sessions expire) and run `sd --install-cookies ...` again.

Any equivalent cookie-export extension producing **Netscape `cookies.txt`** works.

### Option B — Local cookies in your data folder

If you keep a `cookies.txt` or `cookies/` folder beside `urls.txt`, `sd` compares those with the protected default and picks the file with the best logged-in cookies for the **target site** (per-site files have priority on ties):

```text
reels/
  urls.txt
  cookies/
    facebook.txt
    instagram.txt
    tiktok.txt
    x.txt
    youtube.txt
  cookies.txt          <- fallback for sites with no better match
```

A local Facebook-only `cookies.txt` won't override logged-in YouTube cookies in the protected default; each URL picks whichever file has the strongest session cookies for its own site. Pass `--cookies PATH` (or set `SOCIAL_DL_COOKIES`) to force one exact file for every site. To force your main data folder from anywhere: `sd --home "C:\Users\sauny\Documents\Code\scripts\reels"`.

### Option C — Browser cookies, no file

Use `-b chrome` (default), `-b edge`, `-b firefox`, etc. **Close that browser completely before running** so its cookie database isn't locked.

- **Windows:** works with Chrome, Edge, Firefox, Brave, etc. (DPAPI).
- **macOS:** Chrome/Edge/Firefox/Safari (may prompt for Keychain access once).
- **Linux:** may require `python3-keyring` and `python3-pycryptodome` for encrypted Chromium/Firefox cookies.

> 🔒 **Security:** `cookies.txt` contains your live login session. The protected default lives in your user app config folder; never commit it or share it, and run `sd --reset-cookies --yes` when finished.

---

## How skipping works (file name + size + format)

Files are saved as:

```text
<downloads folder>/<site>/<ID>_<uploader>_<title>.<ext>
```

The **video ID from the link comes first**, so `sd` knows the expected filename before it even contacts the site:

1. **Before downloading**, it extracts the ID from the URL (Facebook Reel, YouTube `v=`/Shorts, TikTok, Instagram, X status, Vimeo, etc.) and looks for a matching file in `<downloads folder>/<site>/`.
2. **Offline / no metadata:** any non-empty matching file → `[SKIP] ... -- already on disk (offline check)`. No error, no `yt-dlp` launch.
3. **Online:** it runs a quick `--simulate` metadata check to get the expected **format (extension)** and **file size**, then verifies the existing file:
   - Same format and size ≥ 90% of expected → `[SKIP] ... -- name + size + format matched`.
   - Truncated / partial (e.g. 1 MB of a 20 MB Reel, or 0 bytes) → the bad file is **replaced** with a fresh download.
   - Different format (e.g. `.webm` on disk but `.mp4` requested, or `--audio` wanting `.mp3`) → the old file is kept and the requested format is downloaded alongside it.
4. No matching file → downloads immediately (`check: no matching file on disk -- downloading`).
5. For **channels / playlists** (where there is no single video ID in the link), `archive.txt` plus `--no-overwrites` remembers what was already fetched so repeat runs only grab new uploads.

---

## Supported platforms

Powered by `yt-dlp`'s extractors. Status reflects [yt-dlp's supported sites list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) (sites can break or recover over time; the reliable test is trying a link).

| Platform | Direct links | Channel / profile / playlist | Login cookies |
|---|---|---|---|
| **Facebook** (Reels, videos, ads) | ✅ | ❌ `/reels/` tab — use `collect.js` | Usually yes |
| **YouTube** (videos, Shorts, playlists, channels) | ✅ | ✅ best support (`/@channel/videos`, `/@channel/shorts`, `/playlist`) | Only for age-restricted / private / high-res |
| **TikTok** (videos, `vm.tiktok.com`, LIVE) | ✅ | ✅ `tiktok:user` (`@creator`) | Often yes |
| **Instagram** (posts, Reels, Stories, tags) | ✅ | ⚠️ profile extractor currently marked broken | Yes |
| **X / Twitter** (posts, videos, Spaces) | ✅ | limited (single `/status/` links) | Usually yes |
| **LinkedIn** (posts, Learning, Events) | ✅ | ❌ company `/posts/` tab — paste post links | Usually yes |
| **Vimeo, SoundCloud, Dailymotion, Twitch, Reddit, Pinterest, Bluesky** and 1600+ more | ✅ | varies (Vimeo/SoundCloud/Dailymotion/Twitch profiles work) | varies |
| **Threads** | ❌ no dedicated extractor (occasional embed fallback only) | ❌ | — |

---

## Getting the links

### A. Paste links directly

Copy any supported URL and pass it to `sd` (see commands above), or run `sd --urls` to open `urls.txt` in your editor, paste many links and save. Messy text, quotes, commas, and multiple links per line are fine; duplicates are removed automatically.

### B. Facebook Reels tab collector (`collect.js`)

The same script works in **Chrome, Edge, Firefox and Brave** on Windows, macOS and Linux — it only uses standard browser console APIs. It is **Facebook-only**; other platforms use direct links or channel URLs.

1. Open the Facebook **Reels** tab while logged in (e.g. `https://www.facebook.com/emberveilfilms/reels/`).
2. Press `F12` → **Console**.
3. If the browser warns about pasting, type `allow pasting` and press Enter first.
4. Run `sd copy-collect` to put `collect.js` on your clipboard (or `sd collect` to print it in the terminal), then paste into the Console and press Enter. It scrolls through the feed, removes duplicates, and copies links to your clipboard. If `copy()` is unavailable in that browser, it prints the links so you can copy them manually.
5. Paste into `urls.txt` (`sd --urls`) and run `sd`.

`sd` detects `/<page>/reels/`, `/videos/` and `/posts/` tab links and prints this hint instead of an error:

```text
[SKIP] Facebook page tabs cannot be listed from a link.
  Open the Reels tab in your browser, scroll, then run: sd copy-collect
  Paste the copied links into urls.txt and run: sd
```

### collect.js (full source, also saved in this folder)

```javascript
// FB Reels link collector - Developed by Blessed Tanaka Saunyama (https://saunymabt.dev)
// Paste this in the browser DevTools Console (F12 -> Console)
// on the Facebook Reels tab. It auto-scrolls, collects reel links,
// removes duplicates, then copies the result to your clipboard.

async function collectReels() {
  const seen = new Set();
  let stableRounds = 0;

  while (stableRounds < 5) {
    document.querySelectorAll('a[href*="/reel/"]').forEach(a => {
      const m = a.href.match(/\/reel\/(\d+)/);
      if (m) seen.add(`https://www.facebook.com/reel/${m[1]}/`);
    });

    const before = seen.size;
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise(r => setTimeout(r, 2000));
    stableRounds = (seen.size === before) ? stableRounds + 1 : 0;
    console.log(`Collected ${seen.size} reels...`);
  }

  const list = [...seen];
  console.log(`Done. Total: ${list.length}`);
  try {
    copy(list.join("\n")); // Chrome/Edge/Firefox DevTools console
    console.log("Copied to clipboard. Paste into urls.txt");
  } catch (e) {
    console.log("Could not auto-copy. Copy the array below manually:");
    console.log(list.join("\n"));
  }
  return list;
}

collectReels();
```

---

## Offline & disconnected-drive behavior

- **No Wi-Fi / internet:** `sd` checks each link against files on disk first, so already-downloaded links are skipped even offline. For links that need the network, it prints:

  ```text
  ================================================================
  No internet connection detected.
    Reconnect to Wi-Fi / Ethernet and run again:  sd
    Already-downloaded videos are skipped, so nothing is lost.
  ================================================================
  ```

  If the connection drops mid-run, it stops early, saves attempted failures to `failed.txt`, and shows the same message with the number of remaining URLs.

- **Disconnected drive / missing path** (e.g. you keep `urls.txt`, downloads, or the folder itself on a USB or network drive that got unplugged): no traceback. You get a clear prompt:

  ```text
  Downloads folder is not available:
    E:\reels\downloads

  The drive may be disconnected or the folder may have been moved.
  Reconnect it, then press Enter to retry, type 'w' to auto-wait, or 'q' to quit.
    [Enter = retry / w = wait / q = quit]
  ```

  - **Enter** — re-check immediately (reconnect the drive and press Enter).
  - **`w`** — auto-wait, checking every 5 seconds until the path reappears, then **continues automatically** from the same URL (no restart needed).
  - **`q`** — quit cleanly.

  If the drive disappears **during** a download, the same prompt appears and the current URL is retried once the path returns.

> Note: if your terminal itself cannot `cd` into a disconnected drive, Windows PowerShell will show its own error before Python starts — reconnect the drive first, or run `sd` from a path that still exists and point to your list with `sd E:\reels\urls.txt`.

---

## Files in this folder

| File | Purpose |
|---|---|
| `dl.py` | Local launcher (uses the installed `sd` code from `src/social_dl`) |
| `urls.txt` | Default input list of links (messy format OK, `#` comments ignored; created locally, gitignored) |
| `urls.example.txt` | Commented `urls.txt` template shipped with the package/repo (uncomment examples to use) |
| `settings.example.txt` | Commented `settings.txt` template shipped with the package/repo (all settings explained) |
| `listed.txt` | Appended by `--list`; video links from channel/playlist listings |
| `clean.txt` | Auto-generated deduplicated URL list |
| `failed.txt` | Auto-generated when a link fails (retry with `sd failed.txt`) |
| `archive.txt` | Auto-generated record of downloaded IDs (skip on future runs) |
| `downloads/<site>/` | Videos grouped by platform (only if you set downloads root to the data folder) |
| `collect.js` | Browser console script for Facebook Reels links |
| `cookies.txt` | Optional local cookie export (gitignored) |
| `cookies/` | Optional local per-site cookie exports (gitignored) |
| `README.md`, `LICENSE`, `.gitignore` | Documentation, license, repo hygiene |

Protected user config folder (outside this repo):

| File | Purpose |
|---|---|
| `%APPDATA%\Social Downloader\cookies.txt` / `~/.config/social-downloader/cookies.txt` | Protected default cookies file |
| `%APPDATA%\Social Downloader\settings.txt` / `~/.config/social-downloader/settings.txt` | All saved settings (open with `sd --settings`) |
| `cookies.bak.txt` | Automatic backup made by `--install-cookies` |

Output legend: `[ OK ]` new file(s) with size and elapsed time · `[SKIP]` already in archive/downloaded · `[FAIL]` failed (saved to `failed.txt`) · `[LIST]` items appended to `listed.txt`.

### Settings in code (`src/social_dl/cli.py`)

These constants at the top of `cli.py` are the built-in defaults; you can edit them in a source clone:

| Constant | Default | Meaning |
|---|---|---|
| `URLS_FILE` | `urls.txt` | Default input file |
| `LIST_FILE` | `listed.txt` | Default `--list` output file |
| `OUTPUT_DIR` / `APP_DOWNLOADS_DIR` | `downloads` / `Social Downloader` (`social-downloader` on macOS/Linux) | Legacy subfolder name and built-in default app folder under `<user>/Videos` |
| `OUT_MODE_ENV` / `OUT_MODE_DEFAULT` / `OUT_MODE_CURRENT` | `SOCIAL_DL_OUT_MODE` / `default` / `current` | Built-in Videos/<app> vs current-folder download root |
| `URLS_ENV` | `SOCIAL_DL_URLS` | Fixed `urls.txt` path independent of current folder |
| `COOKIES_DIR` | `cookies` | Per-site local cookie folder name |
| `COOKIES_FILE` | `cookies.txt` | Local and protected default cookie filename |
| `COOKIES_FROM_BROWSER` | `chrome` | Default browser for `-b` fallback |
| `CONFIG_APP` / `CONFIG_APP_LOWER` | `Social Downloader` / `social-downloader` | Protected config folder names |
| `COOKIES_ENV` | `SOCIAL_DL_COOKIES` | Env var set by `--set-cookies` |
| `EDITOR_ENV` | `SOCIAL_DL_EDITOR` | Env var for `--edit-cookies` editor |
| `MIN_FREE_ENV` | `SOCIAL_DL_MIN_FREE_GIB` | Env var set by `--set-min-free` |
| `MIN_FREE_GIB` | `5.0` | Low-space warning threshold in GiB |
| `QUALITY_ENV` | `SOCIAL_DL_QUALITY` | Env var set by `--set-quality` |
| `DEFAULT_QUALITY` | `720` | Default max video height in pixels (`0` = best available) |
| `SETTINGS_FILE` | `settings.txt` | Unified settings file name in the config folder |
| `LIMIT_ENV` / `AFTER_ENV` / `BROWSER_ENV` | `SOCIAL_DL_LIMIT` / `SOCIAL_DL_AFTER` / `SOCIAL_DL_BROWSER` | Default item limit, date filter, cookie browser |
| `AUDIO_ENV` / `SITE_ENV` / `LIST_FILE_ENV` / `JS_RUNTIME_ENV` | `SOCIAL_DL_AUDIO` / `SOCIAL_DL_SITE` / `SOCIAL_DL_LIST_FILE` / `SOCIAL_DL_JS_RUNTIME` | Default audio mode, site folder, `--list` output file, JS runtime |
| `JS_RUNTIMES` / `SITE_DOMAINS` / `AUTH_COOKIE_NAMES` | `deno`, `node`, `bun`, `quickjs`, `qjs` / site-to-domain map / logged-in cookie names | JS auto-detection order and per-site cookie scoring |
| `OUTPUT_TEMPLATE` | `%(id)s_%(uploader).40s_%(title).70s.%(ext)s` | Filename template (ID first for offline skip) |

Environment variables (all also managed by `settings.txt`): `SOCIAL_DL_HOME`, `SOCIAL_DL_OUT_MODE`, `SOCIAL_DL_DOWNLOADS`, `SOCIAL_DL_URLS`, `SOCIAL_DL_COOKIES`, `SOCIAL_DL_EDITOR`, `SOCIAL_DL_MIN_FREE_GIB`, `SOCIAL_DL_QUALITY`, `SOCIAL_DL_LIMIT`, `SOCIAL_DL_AFTER`, `SOCIAL_DL_BROWSER`, `SOCIAL_DL_JS_RUNTIME`, `SOCIAL_DL_AUDIO`, `SOCIAL_DL_SITE`, `SOCIAL_DL_LIST_FILE`.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Where are my settings saved / how do I open them? | All settings are in one `settings.txt` next to the default cookies file. Run `sd --settings` to open it in Notepad / mousepad / kate / TextEdit, `sd --settings-path` to see its path, `sd --show-settings` to print it, or `sd --reset-settings --yes` to restore defaults. Deleting the file also resets everything. Individual `--set-*` commands edit this same file. |
| What is `HOME` (`SOCIAL_DL_HOME` / `--home`) for? | It's the **data folder**, not the video folder: `urls.txt`, `clean.txt`, `failed.txt`, `archive.txt`, `listed.txt`, local `cookies.txt` / `cookies/`. `sd --set-home PATH` saves it in `settings.txt`, `sd --home PATH` overrides for one run, `sd --open-home` opens it, and `sd --show-paths` prints it as `Data folder:`. Videos go to `SOCIAL_DL_DOWNLOADS` / `SOCIAL_DL_OUT_MODE` / `-o` (`<root>/<site>/`). |
| Where are videos saved by default / can I use the current folder? | Built-in default is `C:\Users\<you>\Videos\Social Downloader\<site>\` (macOS/Linux `~/Videos/social-downloader/<site>/`). To use the folder where you run `sd` instead: `sd --set-out-mode current` (or `--out-mode current` for one run). `-o` / `--out PATH` always overrides either for that run. |
| How do I open `urls.txt` so I can paste links? | `sd --urls` opens it in your editor (creates it if missing). `sd --urls-path` prints the exact path. Plain `sd` always reads that file unless you pass links, a file, or `--urls-file PATH` as a parameter. Set `sd --set-urls PATH` for a fixed path that never depends on the current folder. |
| Where are my default cookies? | Run `sd --cookies-path`. Paste cookies with `sd --edit-cookies`, or import an export with `sd --install-cookies PATH`. |
| How do I open `cookies.txt` with Notepad / mousepad / kate / TextEdit? | `sd --edit-cookies` picks the right editor automatically. Manual: `notepad "%APPDATA%\Social Downloader\cookies.txt"` (Windows), `mousepad ~/.config/social-downloader/cookies.txt` or `kate ...` (Linux), `open -t ~/.config/social-downloader/cookies.txt` (macOS). |
| Local vs default cookies? | For each URL, `sd` picks the cookie file with the best logged-in session cookies for that site among `cookies/<site>.txt`, local `cookies.txt`, protected default `cookies/<site>.txt`, and protected default `cookies.txt`. Pass `--cookies PATH` (or set `SOCIAL_DL_COOKIES`) to force one exact file for all sites. Run `sd --show-paths` to see what's active. |
| YouTube says "Sign in to confirm you're not a bot" / "No supported JavaScript runtime"? | Make sure `SOCIAL_DL_COOKIES` isn't forcing a guest/other-site cookie file (comment it out in `settings.txt`), install **logged-in** YouTube cookies (`sd --install-cookies PATH`), and have `node` or `deno` available (`SOCIAL_DL_JS_RUNTIME=auto` by default). See [YouTube JS challenges / bot checks](#youtube-js-challenges--bot-checks). |
| Windows console crashes with `UnicodeEncodeError: 'charmap' codec`? | Fixed: `sd` reconfigures stdout/stderr to replace unencodable characters so fullwidth colons/emoji in video titles never crash a cp1252 console. |
| Does `sd --list` need cookies? | No. `--list` uses **no cookies**, so public channels list fine; private or login-only channels may list empty. Results are appended to `listed.txt` (or `--list-file PATH`) as `title \| id \| url`, and `sd listed.txt` downloads them. For private channels, use `sd <channel URL>` with cookies instead. |
| Can I paste a Facebook `/reels/` page link like a YouTube channel? | No. `yt-dlp` handles single Facebook Reel/video links, but has no extractor for a page's Reels, Videos or Posts tab — `sd` shows a hint instead of an error. Open the tab, scroll, run `sd --collector` (or paste `collect.js` in the console), then paste the copied links into `urls.txt` and run `sd`. |
| Does this work on macOS and Linux too? | Yes, same package and `pip install` command. Folder paths use `/` instead of `\`, `--set-*` commands write to `~/.config/social-downloader/settings.txt` (`sd --settings`), and `-b` accepts the browsers installed there (`chrome`, `firefox`, `safari`, ...). On Linux, browser cookies may need `python3-keyring` and `python3-pycryptodome`. |
| `urls.txt`, `cookies.txt`, or `downloads/` is missing | No setup needed: `urls.txt` is auto-created with instructions; cookies are optional — `sd` falls back to the protected default, browser cookies (`-b chrome`), or anonymous access; downloads, `clean.txt`, `archive.txt`, and `failed.txt` are auto-created when needed. Only a missing `--home` / input file triggers the disconnected-path prompt (`Enter` retry, `w` wait, `q` quit). |
| Low disk space / "No space left on device" | `sd` prompts automatically below 5 GiB free: paste a new folder path on another drive for the remaining items, `p` to pause, Enter to continue anyway, or `q` to quit. Adjust with `--min-free GIB`, save with `--set-min-free GIB`, or disable with `--min-free 0`. Lower the quality with `-q 480` to save space. |
| Videos are bigger than I want / quality is too low | Default is 720p max (`-q 720`), picking the highest available ≤ 720p. Use `-q 480` or `-q 360` for smaller files, `-q 1080` / `-q 2160` for higher, `--quality best` for no cap, or `sd --set-quality HEIGHT` to save it. |
| Can I change the output drive while `sd` is running? | Yes. Type a new folder path between downloads to redirect all remaining items there (and optionally make it permanent), or type `p` to pause first. It also prompts automatically when free space drops below the threshold. |
| Login / private-content errors | Re-export cookies and run `sd --install-cookies PATH`, or use `-b chrome`/`-b edge` with the browser closed |
| `Chrome cookie DB` locked error | Close Chrome/Edge fully, or use a `cookies.txt` file |
| 403 / rate-limited on Instagram or X | Cookies required; also slow down with fewer links per run |
| `yt-dlp not found` | `python -m pip install -U yt-dlp`, or let the script auto-install |
| Some links fail | Re-run `sd failed.txt`; completed items are skipped |
| Site suddenly stops working | `yt-dlp` extractors break when sites change: `python -m pip install -U yt-dlp` |

Only download content you own or have permission to save, and respect each platform's terms of service.

---

## License & author

MIT License — see [LICENSE](LICENSE).

**Developed by Blessed Tanaka Saunyama** · [saunymabt.dev](https://saunymabt.dev)
