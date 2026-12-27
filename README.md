# Social Downloader (`sd` / `social-dl`)

A clean, cross-platform **yt-dlp** CLI for downloading Reels, videos, Shorts, audio, and entire channels from Facebook, Instagram, TikTok, X/Twitter, YouTube, and 1600+ other sites — with readable status output, cookie/session handling, offline protection, and disconnected-drive recovery.

**Developed by Blessed Tanaka Saunyama** — [saunymabt.dev](https://saunymabt.dev)

---

## Install (one command, then just run `sd`)

Python 3.10+ is required once; after that you never type `python` to run the app.

**Install straight from the public GitHub repo (Windows / Linux / Mac):**
```powershell
pip install git+https://github.com/blessedsaunyama/social-downloader.git
```
**Or from a local clone of this folder:**
```powershell
pip install .
```
> Optional: `pipx install .` installs it in an isolated environment (install `pipx` first with `pip install pipx`).

This installs two commands on your PATH — **`sd`** (short) and **`social-dl`** — plus the `yt-dlp` dependency automatically.

**Run it from any folder:**
```powershell
cd C:\path\to\my-downloads
sd
```
The app is installed globally, and it uses **local files first, then your permanent default folder**:

| Priority | Data folder (for `urls.txt`, `cookies.txt`, `archive.txt`) |
|---|---|
| 1 | `--home PATH` — one-off override, always wins |
| 2 | Current folder — **if it contains `urls.txt`, `cookies.txt`, or `cookies/`** |
| 3 | `SOCIAL_DL_HOME` — permanent default folder |
| 4 | Current folder — creates a fresh `urls.txt` template |

Auto-generated files (`clean.txt`, `archive.txt`, `failed.txt`) do **not** count as local data, so an empty folder won't hijack your permanent default on later runs. The banner prints `Data: ...` and `Downloads: ...` so you can always see which folders were chosen.

### Setting permanent default folders (no need to `cd` or copy files)

Use the built-in commands — they save the setting for your user account:
```powershell
sd --set-home "C:\Users\sauny\Documents\Code\scripts\reels"
sd --set-out  "C:\Users\sauny\Videos\social_dl"
```
Or set the environment variables yourself (Windows):
```powershell
setx SOCIAL_DL_HOME "C:\Users\sauny\Documents\Code\scripts\reels"
setx SOCIAL_DL_DOWNLOADS "C:\Users\sauny\Videos\social_dl"
```
Or override for just one run:
```powershell
sd --home C:\Users\sauny\Documents\Code\scripts\reels --out D:\Videos
```
Downloads precedence: `--out` > `SOCIAL_DL_DOWNLOADS` > `<data folder>\downloads`. Videos go to `<downloads folder>\<site>\`; because the downloads folder can stay shared, the ID + size + format skip check works even when you switch data folders.

> `--set-home` / `--set-out` and `setx` take effect in **newly opened** terminals (not the one you ran them in).

**Default behavior:** `sd` cleans/deduplicates links into `clean.txt`, checks each link's expected file on disk **before** downloading (name, size, and format), saves videos to `<downloads folder>\<site>\`, remembers channel IDs in `archive.txt`, and prints `[ OK ] / [SKIP] / [FAIL]` plus a final summary.

Running from source without installing also works: `python dl.py` (or `python -m social_dl.cli`).

---

## Requirements

1. **Python 3.10 or newer** (required to run `dl.py`).
   - Check in terminal: `python --version` (or `python3 --version` on Linux/macOS).
   - If not installed: [python.org/downloads](https://www.python.org/downloads/) — on Windows tick **"Add python.exe to PATH"** during installation.
2. **`yt-dlp` library** (the download engine).
   - The script installs it automatically on first run.
   - To install or update manually:
     ```powershell
     python -m pip install -U yt-dlp
     ```
   - Verify: `python -m yt_dlp --version`
   - On Linux, browser cookie decryption may also need `python3-keyring` and `python3-pycryptodome`.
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
| **Facebook** (Reels, videos, ads) | ✅ | page/video lists via yt-dlp | Usually yes |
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
| `--list` | List items (`title \| id \| url`) without downloading | `sd --list https://www.youtube.com/@Channel/videos` |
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

Paste the channel or profile URL and let `yt-dlp` enumerate it — no collector script needed:

```powershell
sd https://www.youtube.com/@SomeChannel/videos
sd -l 30 --after 20260101 https://www.youtube.com/@SomeChannel/shorts
sd --list https://www.youtube.com/playlist?list=PLAYLIST_ID
sd -l 50 https://www.tiktok.com/@creator
```

`--limit` and `--after` are strongly recommended so a large channel doesn't pull thousands of videos unintentionally. `archive.txt` makes repeat runs skip everything already downloaded.

---

## Getting the links

### A. Paste links directly
Copy any supported URL from your browser and pass it to `dl.py` (see commands above), or paste many links into `urls.txt` — messy text, quotes, commas, and multiple links per line are all fine. Duplicates are removed automatically.

### B. Facebook Reels tab collector (`collect.js`)
1. Open the Facebook page's **Reels** tab while logged in.
2. Press `F12` → **Console**.
3. If Chrome warns about pasting, type `allow pasting` and press Enter first.
4. Paste the contents of `collect.js` and press Enter. It auto-scrolls, deduplicates, and copies links to your clipboard.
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

`dl.py` automatically picks `cookies/<site>.txt` for each URL, prints which cookie source it used, and falls back to `cookies.txt` (Facebook) or browser cookies.

### Option C — Browser cookies, no file

Set `COOKIES_FROM_BROWSER` at the top of `dl.py` (default `"chrome"`), or pass `-b edge` / `-b firefox`. **Close that browser completely before running** so its cookie database isn't locked.

- **Windows:** works with Chrome, Edge, Firefox, Brave, etc. (DPAPI).
- **macOS:** Chrome/Edge/Firefox/Safari (may prompt for Keychain access once).
- **Linux:** may require `python3-keyring` and `python3-pycryptodome` for encrypted Chromium/Firefox cookies.

> 🔒 **Security:** `cookies.txt` contains your live login session. Keep it private, never commit it (it is in `.gitignore`), and delete it when finished.

---

## Offline & disconnected-drive behavior

- **No Wi-Fi / internet:** `dl.py` checks each link against files on disk first — already-downloaded links are skipped cleanly even offline. For links that need the network, instead of a wall of `yt-dlp` errors, it prints:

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
  Output folder is not available:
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
| `dl.py` | Main downloader CLI |
| `urls.txt` | Default input list of links (messy format OK) |
| `clean.txt` | Auto-generated deduplicated URL list |
| `failed.txt` | Auto-generated when a link fails (retry with `sd failed.txt`) |
| `archive.txt` | Auto-generated record of downloaded IDs (skip on future runs) |
| `downloads/<site>/` | Videos grouped by platform |
| `collect.js` | Browser console script for Facebook Reels links |
| `cookies.txt` | Optional Facebook cookie export (gitignored) |
| `cookies/` | Optional per-site cookie exports (gitignored) |
| `README.md`, `LICENSE`, `.gitignore` | Documentation, license, repo hygiene |

Output legend: `[ OK ]` new file(s) with size and elapsed time · `[SKIP]` already in archive/downloaded · `[FAIL]` failed (saved to `failed.txt`) · `[LIST]` listing only.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Does `sd --list` need cookies? | `--list` deliberately uses **no cookies** (it never loads `cookies.txt` or browser cookies). Public channels/profiles list fine; private, age-gated, or login-only channels may list empty or fail — use `sd <channel URL>` (without `--list`) with cookies to download them. |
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
