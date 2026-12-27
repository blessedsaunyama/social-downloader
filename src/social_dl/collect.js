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
    await new Promise(r => setTimeout(r, 2000)); // wait for reels to load
    stableRounds = (seen.size === before) ? stableRounds + 1 : 0;
    console.log(`Collected ${seen.size} reels...`);
  }

  const list = [...seen];
  console.log(`Done. Total: ${list.length}`);
  try {
    copy(list.join("\n")); // works in Chrome/Edge DevTools console
    console.log("Copied to clipboard. Paste into urls.txt");
  } catch (e) {
    console.log("Could not auto-copy. Copy the array below manually:");
    console.log(list.join("\n"));
  }
  return list;
}

collectReels();
