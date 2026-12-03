"""Download CHP's incident file once, update the map data and add a line to the log."""
import base64, csv, gzip, hashlib, json, os, pathlib, re, time, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

URL = os.environ.get("CHP_URL", "https://media.chp.ca.gov/sa_xml/sa.xml")
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
LOG, HASH = SITE / "feed-log.csv", SITE / "last-hash.txt"
now = datetime.now(ZoneInfo("America/Los_Angeles")).strftime("%Y-%m-%d %H:%M:%S")
modified = records = changed = ""
try:
    req = urllib.request.Request(URL, headers={"Accept-Encoding": "gzip", "User-Agent": "chp-feed-check"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
        modified = r.headers.get("Last-Modified", "")
        sent = f'encoding={r.headers.get("Content-Encoding")} length-header={r.headers.get("Content-Length")} transfer={r.headers.get("Transfer-Encoding")}'
    if b"</State>" not in raw:
        result, modified = f"incomplete file ({len(raw)} bytes received; {sent})", ""
    else:
        result = "ok"
        records = len(re.findall(rb"<Log\s+ID\s*=", raw))
        digest = hashlib.sha256(raw).hexdigest()
        changed = "no" if HASH.exists() and HASH.read_text() == digest else "yes"
        HASH.write_text(digest)
        # Keep only what the map needs: drop dispatcher notes and unit activity.
        slim = re.sub(rb"<LogDetails\b[^>]*?(/>|>.*?</LogDetails>)", b"", raw, flags=re.S)
        feed = {"modified": modified, "b64": base64.b64encode(slim).decode()}
        (SITE / "data.js").write_text("window.CHP_FEED=" + json.dumps(feed) + ";\n")
except Exception as e:
    result = "could not download (" + type(e).__name__ + (" " + str(e.code) if hasattr(e, "code") else "") + ")"

status = {"checked": int(time.time() * 1000), "result": result}
(SITE / "status.js").write_text("window.CHP_STATUS=" + json.dumps(status) + ";\n")
new = not LOG.exists()
with LOG.open("a", newline="") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["checked_at_pacific", "result", "chp_file_updated", "records", "changed_since_last_check"])
    w.writerow([now, result, modified, records, changed])
print(now, result, records, changed)
