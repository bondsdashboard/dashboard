"""Build share/grenke-issued-bonds.html: a single file you can email or attach.

Run by the GitHub Action after each monthly refresh (and by hand with
`python scripts/build_share.py path/to/d3.min.js`).

When opened, the file fetches the latest data/*.json from this public repo
(raw.githubusercontent.com allows that from any page), so a copy sent months
ago still shows the latest month-end figures. If there's no connection, it
falls back to the data embedded at build time and says "Offline copy".
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REMOTE = "https://raw.githubusercontent.com/bondsdashboard/dashboard/main/"
D3_TAG = '<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>'
GEO_TAG = '<script src="d3geo.js"></script>'

OLD_LOAD = """  async function load(id, url) {
    try {
      const r = await fetch(url + '?v=' + Date.now(), { cache: 'no-store' });"""
NEW_LOAD = """  async function load(id, url) {
    const E = window.__GB_EMBED__;
    if (id === 'world') { store[id] = { status: 'ok', data: E.world, meta: [] }; return; }
    try {
      const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 8000);
      const r = await fetch(window.__GB_REMOTE__ + url + '?v=' + Date.now(), { cache: 'no-store', signal: ctl.signal });
      clearTimeout(t);
      if (!r.ok) throw new Error(r.status);
      const j = await r.json();
      store[id] = { status: 'ok', data: Array.isArray(j) ? j : j.rows || j.data || j, meta: [] };
    } catch (e) {
      window.__GB_OFFLINE__ = true;
      store[id] = { status: 'ok', data: E[id], meta: [] };
    }
    return;
    try {
      const r = await fetch(url + '?v=' + Date.now(), { cache: 'no-store' });"""


def safe(s):
    return s.replace("</script", "<\\/script")


def main():
    d3 = Path(sys.argv[1]).read_text(encoding="utf-8")
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    geo = (ROOT / "d3geo.js").read_text(encoding="utf-8")
    embed = {k: json.loads((ROOT / "data" / f"{k}.json").read_text(encoding="utf-8")) for k in ("bonds", "fx", "meta", "world")}

    # the emailed file can't be installed or use offline caching: drop the app tags
    if page.count("<!--app-->") == 1:
        page = page[:page.index("<!--app-->")] + page[page.index("<!--/app-->") + len("<!--/app-->"):]
    for old, new in [
        (D3_TAG, "<script>" + safe(d3) + "</script>\n<script>window.__GB_REMOTE__ = " + json.dumps(REMOTE)
         + ";\nwindow.__GB_EMBED__ = " + safe(json.dumps(embed, ensure_ascii=False, separators=(",", ":"))) + ";</script>"),
        (GEO_TAG, "<script>" + safe(geo) + "</script>"),
        (OLD_LOAD, NEW_LOAD),
    ]:
        if page.count(old) != 1:
            sys.exit(f"index.html changed; can't find: {old[:60]}...")
        page = page.replace(old, new)

    out = ROOT / "share" / "grenke-issued-bonds.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out} ({len(page):,} bytes)")


if __name__ == "__main__":
    main()
