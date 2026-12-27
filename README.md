# Social Downloader (`sd` / `social-dl`)

A cross-platform **yt-dlp** CLI for downloading Reels, videos, Shorts, audio, and channels from Facebook, Instagram, TikTok, X/Twitter, YouTube and other sites. Handles cookies, skips files you already have, and recovers from offline or disconnected drives.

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

### Set your folders once

**Windows (PowerShell):**
```powershell
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels"
sd --set-out  "C:\Users\sauny\Videos\social_dl"
```
**macOS / Linux:**
```bash
sd --set-home "$HOME/reels-data"
sd --set-out  "$HOME/Videos/social_dl"
```
`--set-home` saves `SOCIAL_DL_HOME` (links, cookies, archive) and `--set-out` saves `SOCIAL_DL_DOWNLOADS` (videos). On Windows they use `setx`; on macOS/Linux they write to `~/.bashrc` or `~/.zshrc`. Both take effect in **newly opened terminals**.

To set them by hand instead: `setx SOCIAL_DL_HOME "..."` on Windows, or `export SOCIAL_DL_HOME="..."` in your shell profile on macOS/Linux.

### Where files come from

The program is installed once; the data is chosen per run:

| Priority | Data folder (`urls.txt`, `cookies.txt`, `archive.txt`) |
|---|---|
| 1 | `--home PATH` — one-off override |
| 2 | Current folder, **if it has `urls.txt`, `cookies.txt`, or `cookies/`** |
| 3 | `SOCIAL_DL_HOME` — saved default |
| 4 | Current folder — creates a fresh `urls.txt` |

Generated files (`clean.txt`, `archive.txt`, `failed.txt`) don't count as local data, so running `sd` in an empty folder won't replace your saved default. The banner shows the `Data:` and `Downloads:` folders actually used.

Downloads follow `--out` > `SOCIAL_DL_DOWNLOADS` > `<data folder>/downloads`, saved under `<downloads folder>/<site>/`. Paths are handled by Python's `pathlib`, so `\` on Windows and `/` on macOS/Linux both work.

```powershell
sd                                        # use local files or saved defaults
sd --home D:\reels-data --out D:\Videos   # override both for one run
```

**Default behavior:** `sd` deduplicates links into `clean.txt`, checks each expected file on disk **before** downloading (name, size, format), saves videos to `<downloads folder>/<site>/`, remembers channel IDs in `archive.txt`, and prints `[ OK ] / [SKIP] / [FAIL]` plus a summary.

Running from source also works: `python dl.py` (or `python3 -m social_dl.cli`).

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
3. **Cookies for login-gated sites** (optional but usually needed for Facebook, Instagram, TikTok, X):
   - **Extension method:** [Chrome extension](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc?hl=en) · [Edge extension](https://microsoftedge.microsoft.com/addons/detail/get-cookiestxt-locally-/pkfhjbingbjbnbgaddjphpapocegddbo) · or any equivalent Netscape `cookies.txt` exporter. See [Cookies / login](#cookies--login-for-private-or-login-gated-content).
   - **No-extension method:** `-b chrome` / `-b edge` / `-b firefox` (browser closed) or `--no-cookies` for public content.
4. **Internet connection** (already-downloaded files can still be verified and skipped offline).
5. **Disk space** for the videos; `downloads/<site>/` is created automatically.

---

## How skipping works (file name + size + format)

Files are saved as:

```text
downloads/<site>/<ID>_<uploader>_<title>.<ext>
```

The **video ID from the link comes first**, so the script knows the expected filename before it even contacts the site:

1. **Before downloading**, it extracts the ID from the URL (Facebook Reel, YouTube `v=`/Shorts, TikTok, Instagram, X status, Vimeo, etc.) and looks for a matching file in `downloads/<site>/`.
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
| **X / Twitter** (posts, videos, Spaces) | ✅ | limited | Usually yes |
| **Vimeo, Reddit, Pinterest, LinkedIn, Twitch, Bluesky, Dailymotion, SoundCloud** and 1600+ more | ✅ | varies | varies |
| **Threads** | ❌ no dedicated extractor (occasional embed fallback only) | ❌ | — |

---

## Commands & options

Flags start with `-` or `--` and can appear **before, between, or after** links.

```powershell
# 1. Download everything in urls.txt (default)
sd

# 2. Download only the link(s) you paste — one or several, space-separated
sd https://www.facebook.com/reel/1234567890/
sd https://www.facebook.com/reel/1234567890/ https://x.com/user/status/987654321/

# 3. Messy paste in quotes also works (commas, quotes, multiple links)
sd "'https://www.facebook.com/reel/123/', https://www.youtube.com/watch?v=abc123"

# 4. Retry only previously failed links
sd failed.txt

# 5. Any other text file of links
sd my_batch.txt
```

### Options

| Option | What it does | Example |
|---|---|---|
| `-l`, `--limit N` | Max items from a channel/playlist (`--playlist-end N`) | `sd -l 20 https://www.youtube.com/@Channel/videos` |
| `--after YYYYMMDD` | Only uploads on/after that date | `sd --after 20260101 https://www.youtube.com/@Channel/videos` |
| `--list` | List channel items (`title \| id \| url`), show them and append to `listed.txt` | `sd --list https://www.youtube.com/@Channel/videos` |
| `--list-file PATH` | Change where `--list` appends its results (default: `listed.txt`) | `sd --list --list-file channels.txt https://www.youtube.com/@Channel/videos` |
| `--audio` | Audio only, MP3 (`-x --audio-format mp3`) | `sd --audio https://www.youtube.com/watch?v=ID` |
| `-b`, `--browser NAME` | Cookie browser: `chrome`, `edge`, `firefox`, `brave`, `safari`, or `none` | `sd -b edge https://x.com/user/status/123/` |
| `--no-cookies` | Ignore all cookies | `sd --no-cookies https://www.youtube.com/watch?v=ID` |
| `-s`, `--site NAME` | Force a subfolder under `downloads/` | `sd -s sermons https://youtube.com/@Channel/videos` |
| `-h`, `--help` | Full help and examples | `sd -h` |
| `--home PATH` | Data folder for `urls.txt`, `cookies.txt`, `archive.txt` (one-off override) | `sd --home D:\reels-data` |
| `-o`, `--out PATH` | Downloads folder (one-off override); videos go to `PATH\<site>\` | `sd --out D:\Videos` |
| `--set-home PATH` | Save permanent default data folder (`SOCIAL_DL_HOME`) and exit | `sd --set-home D:\reels-data` |
| `--set-out PATH` | Save permanent default downloads folder (`SOCIAL_DL_DOWNLOADS`) and exit | `sd --set-out D:\Videos` |
| `--collector` | Print the Facebook Reels browser console collector code | `sd --collector` |
| `--version` | Version and author | `sd --version` |

### Whole channels / profiles

Paste the channel or profile URL and let `yt-dlp` enumerate it:

```powershell
sd https://www.youtube.com/@SomeChannel/videos
sd -l 30 --after 20260101 https://www.youtube.com/@SomeChannel/shorts
sd --list https://www.youtube.com/@SomeChannel/videos
sd listed.txt
sd -l 50 https://www.tiktok.com/@creator
```

`--list` prints `title | id | url` for each item and **appends** the results to `listed.txt` in your data folder (or `--list-file PATH`). Nothing is downloaded and no cookies are used, so public channels work; private or login-only channels may list empty. You can then run `sd listed.txt` to download the video links from that file.

`--limit` and `--after` are recommended for large channels. `archive.txt` makes repeat runs skip everything already downloaded.

---

## Getting the links

### A. Paste links directly
Copy any supported URL and pass it to `sd` (see commands above), or paste many links into `urls.txt`. Messy text, quotes, commas, and multiple links per line are fine; duplicates are removed automatically.

### B. Facebook Reels tab collector (`collect.js`)
The same script works in **Chrome, Edge, Firefox and Brave** on Windows, macOS and Linux — it only uses standard browser console APIs.

1. Open the Facebook **Reels** tab while logged in.
2. Press `F12` → **Console**.
3. If the browser warns about pasting, type `allow pasting` and press Enter first.
4. Paste `collect.js` (or run `sd --collector` to print it) and press Enter. It scrolls through the feed, removes duplicates, and copies links to your clipboard. If `copy()` is unavailable in that browser, it prints the links so you can copy them manually.
5. Paste into `urls.txt` and run `sd`.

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

> `collect.js` is Facebook-only. Other platforms use direct links or channel URLs.

---

## Cookies / login (for private or login-gated content)

Most social sites require a logged-in session. You have three ways to provide it — pick whichever is easiest on your OS.

### Option A — Cookie export extension (recommended, works on Windows / Linux / Mac)

Install **Get cookies.txt LOCALLY** (free, open source, exports the standard Netscape `cookies.txt` format that `yt-dlp` expects):

- **Chrome:** [Get cookies.txt LOCALLY (Chrome Store)](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc?hl=en)
- **Microsoft Edge:** [Get cookies.txt LOCALLY (Edge Add-ons)](https://microsoftedge.microsoft.com/addons/detail/get-cookiestxt-locally-/pkfhjbingbjbnbgaddjphpapocegddbo)
- **Firefox:** search *"Get cookies.txt LOCALLY"* in Firefox Add-ons.

Steps:
1. Install the extension from your browser's official store.
2. Log in to the site you want to download from (e.g. `facebook.com`).
3. Click the extension icon → **Export** (or **Copy cookies.txt**).
4. Save the file as `cookies.txt` in the `reels` folder, **or** copy the exported text and paste/save it into `cookies.txt`.
5. Run `sd`. The script checks the file and warns if cookies are expired.
6. If downloads later fail with login/auth errors, export a fresh `cookies.txt` (sessions expire).

Any equivalent cookie-export extension that produces a **Netscape `cookies.txt`** file will work.

### Option B — Per-site cookie files (for mixed-platform batches)

A cookie export from `facebook.com` only contains Facebook cookies. To mix sites reliably, save each site's export separately:

```text
reels/
  cookies/
    facebook.txt
    instagram.txt
    tiktok.txt
    x.txt
    youtube.txt
  cookies.txt          <- legacy fallback for Facebook
```

`sd` automatically picks `cookies/<site>.txt` for each URL, prints which cookie source it used, and falls back to `cookies.txt` (Facebook) or browser cookies.

### Option C — Browser cookies, no file

Use `-b chrome` (default), `-b edge`, `-b firefox`, etc. **Close that browser completely before running** so its cookie database isn't locked.

- **Windows:** works with Chrome, Edge, Firefox, Brave, etc. (DPAPI).
- **macOS:** Chrome/Edge/Firefox/Safari (may prompt for Keychain access once).
- **Linux:** may require `python3-keyring` and `python3-pycryptodome` for encrypted Chromium/Firefox cookies.

> 🔒 **Security:** `cookies.txt` contains your live login session. Keep it private, never commit it (it is in `.gitignore`), and delete it when finished.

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

- **Disconnected drive / missing path** (e.g. you keep `urls.txt`, `downloads/`, or the folder itself on a USB or network drive that got unplugged): no traceback. You get a clear prompt:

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
| `urls.txt` | Default input list of links (messy format OK) |
| `listed.txt` | Appended by `--list`; video links from channel/playlist listings |
| `clean.txt` | Auto-generated deduplicated URL list |
| `failed.txt` | Auto-generated when a link fails (retry with `sd failed.txt`) |
| `archive.txt` | Auto-generated record of downloaded IDs (skip on future runs) |
| `downloads/<site>/` | Videos grouped by platform |
| `collect.js` | Browser console script for Facebook Reels links |
| `cookies.txt` | Optional Facebook cookie export (gitignored) |
| `cookies/` | Optional per-site cookie exports (gitignored) |
| `README.md`, `LICENSE`, `.gitignore` | Documentation, license, repo hygiene |

Output legend: `[ OK ]` new file(s) with size and elapsed time · `[SKIP]` already in archive/downloaded · `[FAIL]` failed (saved to `failed.txt`) · `[LIST]` items appended to `listed.txt`.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Does `sd --list` need cookies? | No. `--list` uses **no cookies**, so public channels list fine; private or login-only channels may list empty. Results are appended to `listed.txt` (or `--list-file PATH`) as `title \| id \| url`, and `sd listed.txt` downloads them. For private channels, use `sd <channel URL>` with cookies instead. |
| Can I paste a Facebook `/reels/` page link like a YouTube channel? | No. `yt-dlp` handles single Facebook Reel/video links, but has no extractor for a page's Reels, Videos or Posts tab — `sd` shows a hint instead of an error. Open the tab, scroll, run `sd --collector` (or paste `collect.js` in the console), then paste the copied links into `urls.txt` and run `sd`. |
| Does this work on macOS and Linux too? | Yes, same package and `pip install` command. Folder paths use `/` instead of `\`, `--set-home` / `--set-out` write to `~/.bashrc` or `~/.zshrc`, and `-b` accepts the browsers installed there (`chrome`, `firefox`, `safari`, ...). On Linux, browser cookies may need `python3-keyring` and `python3-pycryptodome`. |
| `urls.txt`, `cookies.txt`, or `downloads/` is missing | No setup needed: `urls.txt` is auto-created with instructions; `cookies.txt` / `cookies/` are optional — without them `sd` falls back to browser cookies (`-b chrome` by default) or anonymous access for public content; `downloads/`, `clean.txt`, `archive.txt`, and `failed.txt` are auto-created when needed. Only a missing `--home` / input file triggers the disconnected-path prompt (`Enter` retry, `w` wait, `q` quit). |
| Login / private-content errors | Re-export `cookies.txt`, or use `-b chrome`/`-b edge` with the browser closed |
| `Chrome cookie DB` locked error | Close Chrome/Edge fully, or use `cookies.txt` |
| 403 / rate-limited on Instagram or X | Cookies required; also slow down with fewer links per run |
| `yt-dlp not found` | `python -m pip install -U yt-dlp`, or let the script auto-install |
| Some links fail | Re-run `sd failed.txt`; completed items are skipped |
| Site suddenly stops working | `yt-dlp` extractors break when sites change: `python -m pip install -U yt-dlp` |

Only download content you own or have permission to save, and respect each platform's terms of service.

---

## License & author

MIT License — see [LICENSE](LICENSE).

**Developed by Blessed Tanaka Saunyama** · [saunymabt.dev](https://saunymabt.dev)
