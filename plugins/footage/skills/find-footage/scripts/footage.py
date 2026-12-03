#!/usr/bin/env python3
"""footage.py - keeps a video project's footage safe, licensed and credited.

Run it inside the project folder (or pass --project DIR). Everything is stored in FOOTAGE.json there.
  add FILE --site S --page URL --author NAME --licence L [--id ID] [--media-url URL] [--note TEXT]
  fetch MEDIA_URL --site S --page URL --author NAME --licence L [--id ID] [--note TEXT]
  sheet ID            contact sheet of frames from the whole clip -> assets/sheets/ID.jpg (look at it!)
  approve ID --note TEXT      after looking at the sheet: safe, clean, usable
  reject ID --why TEXT        after looking at the sheet: not usable (stays listed so it is not fetched again)
  cut ID --in SEC --dur SEC [--size 1920x1080] [--fps 30] [--keep-audio] [--out FILE]
  yt-search QUERY [--all] [--browser chrome]    search YouTube (Creative Commons only, unless --all = links only)
  yt-get URL [--section 1:05-1:20] [--own | --owner-checked WHY] [--browser chrome]
  wm-search QUERY [--images] / wm-get "File:NAME"   Wikimedia Commons with licence + author filled in
  list | check | credits
Needs Python 3.8+ and ffmpeg/ffprobe (set FFMPEG / FFPROBE if they are not on PATH). No other packages."""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys, urllib.error, urllib.parse, urllib.request

FF = os.environ.get("FFMPEG", "ffmpeg")
FP = os.environ.get("FFPROBE", "ffprobe")
YT = os.environ.get("YTDLP", "yt-dlp")

LICENCES = {  # name: (credit required, licence page)
    "pexels": (False, "https://www.pexels.com/license/"),
    "pixabay": (False, "https://pixabay.com/service/license-summary/"),
    "mixkit": (False, "https://mixkit.co/license/#videoFree"),
    "coverr": (False, "https://coverr.co/license"),
    "cc0": (False, "https://creativecommons.org/publicdomain/zero/1.0/"),
    "public-domain": (False, ""),
    "cc-by": (True, "https://creativecommons.org/licenses/by/4.0/"),
    "cc-by-sa": (True, "https://creativecommons.org/licenses/by-sa/4.0/"),
    "own": (False, ""),
    "permission": (True, ""),
}
SITES = {  # name: (allowed licences, page hosts, direct-download hosts)
    "pexels": ({"pexels"}, ["pexels.com"], ["videos.pexels.com", "images.pexels.com"]),
    "pixabay": ({"pixabay"}, ["pixabay.com"], ["cdn.pixabay.com"]),
    "mixkit": ({"mixkit"}, ["mixkit.co"], ["assets.mixkit.co"]),
    "coverr": ({"coverr"}, ["coverr.co"], ["cdn.coverr.co", "storage.coverr.co"]),
    "wikimedia": ({"cc0", "cc-by", "cc-by-sa", "public-domain"}, ["commons.wikimedia.org"], ["upload.wikimedia.org"]),
    "archive": ({"public-domain", "cc0", "cc-by", "cc-by-sa"}, ["archive.org"], ["archive.org"]),
    "nasa": ({"public-domain"}, ["nasa.gov"], ["images-assets.nasa.gov"]),
    "esa": ({"cc-by-sa"}, ["esa.int"], ["esa.int"]),
    "youtube": ({"cc-by", "own"}, ["youtube.com", "youtu.be"], []),
    "own": ({"own"}, [], []),
    "permission": ({"permission"}, [], []),
}
UA = "NexAIFootage/0.2.2 (https://github.com/Dan16ssd/nexai-footage) python-urllib"   # Wikimedia asks for a named client + contact page


def open_url(url, tries=4):
    """GET with a proper client name; on 429/503 wait as the site asks (Retry-After, else 15, 30, 60 s) and try again."""
    import time
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == tries - 1:
                die(f"{e.code} from {urllib.parse.urlparse(url).hostname}" + (": too many requests, try again in a few minutes" if e.code == 429 else ""))
            ra = e.headers.get("Retry-After", ""); wait = min(int(ra) if ra.isdigit() else 15 * 2 ** k, 120)
            print(f"{e.code}: the site asks to slow down, waiting {wait} s ({k + 1}/{tries - 1})", flush=True); time.sleep(wait)


MEDIA = (".mp4", ".mov", ".webm", ".mkv", ".m4v", ".jpg", ".jpeg", ".png", ".webp")


def die(msg):
    sys.exit("NO: " + msg)


def host_ok(url, hosts):
    h = (urllib.parse.urlparse(url).hostname or "").lower()
    return urllib.parse.urlparse(url).scheme == "https" and any(h == x or h.endswith("." + x) for x in hosts)


class Project:
    def __init__(self, root):
        self.root = os.path.abspath(root); self.f = os.path.join(self.root, "FOOTAGE.json")
        self.d = json.load(open(self.f, encoding="utf-8")) if os.path.exists(self.f) else {"clips": {}}

    def path(self, *p):
        q = os.path.join(self.root, *p); os.makedirs(os.path.dirname(q), exist_ok=True); return q

    def save(self):
        tmp = self.f + ".part"; json.dump(self.d, open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False); os.replace(tmp, self.f)

    def clip(self, cid):
        if cid not in self.d["clips"]: die(f"no clip '{cid}' in FOOTAGE.json (see: footage.py list)")
        return self.d["clips"][cid]


def probe(f):
    if shutil.which(FP):
        r = subprocess.run([FP, "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", f],
                           capture_output=True, text=True)
        if r.returncode: die(f"cannot read {f}: {r.stderr.strip()[-200:]}")
        j = json.loads(r.stdout); v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
        if not v: die(f"{f} has no picture")
        return {"width": v.get("width"), "height": v.get("height"), "seconds": round(float(j.get("format", {}).get("duration") or 0), 2),
                "has_audio": any(s.get("codec_type") == "audio" for s in j["streams"])}
    e = subprocess.run([FF, "-hide_banner", "-i", f], capture_output=True, text=True).stderr      # no ffprobe: read ffmpeg's summary
    v = re.search(r"Stream #.*?Video:.*?(\d{2,5})x(\d{2,5})", e); d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", e)
    if not v or not d: die(f"cannot read the picture of {f}")
    return {"width": int(v[1]), "height": int(v[2]), "seconds": round(int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), 2),
            "has_audio": bool(re.search(r"Stream #.*?Audio:", e))}


def check_source(a, need_page=True):
    if a.site not in SITES: die(f"site '{a.site}' is not allowed. Allowed: {', '.join(SITES)} (see SOURCES.md)")
    lic, pages, _ = SITES[a.site]
    if a.licence not in lic: die(f"licence '{a.licence}' is not accepted for {a.site}. Accepted: {', '.join(sorted(lic))}")
    if pages:
        if not a.page: die("--page (the clip's own page, where its licence is shown) is required")
        if not host_ok(a.page, pages): die(f"--page must be an https page on {', '.join(pages)}")
    if LICENCES[a.licence][0] and not (a.author or "").strip(): die(f"{a.licence} needs --author for the credit")


def record(p, src, a, media_url=""):
    ext = os.path.splitext(src)[1].lower()
    if ext not in MEDIA: die(f"not a video or picture file: {src}")
    h = hashlib.sha256(open(src, "rb").read()).hexdigest()
    for k, c in p.d["clips"].items():
        if c["sha256"] == h: die(f"this file is already clip '{k}' ({c['status']})")
    cid = a.id or f"c{len(p.d['clips']) + 1:03d}"
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", cid): die("--id may use letters, digits, _ and - only")
    if cid in p.d["clips"]: die(f"id '{cid}' is taken")
    info = {} if ext in (".jpg", ".jpeg", ".png", ".webp") else probe(src)
    dst = p.path("assets", "raw", cid + ext); shutil.copy2(src, dst)
    p.d["clips"][cid] = {"file": os.path.relpath(dst, p.root), "site": a.site, "page": a.page or "", "media_url": media_url,
                         "author": (a.author or "").strip(), "licence": a.licence, "licence_url": LICENCES[a.licence][1],
                         "credit_required": LICENCES[a.licence][0], "licence_name": getattr(a, "licence_name", ""), "note": a.note or "", "sha256": h, **info,
                         "added": datetime.datetime.now().isoformat(timespec="seconds"), "status": "unchecked"}
    p.save(); print(f"added {cid}: {dst} {info}\nNext: footage.py sheet {cid}, look at the picture, then approve or reject.")


def cmd_add(p, a):
    if not os.path.isfile(a.file): die(f"no file {a.file}")
    check_source(a)
    if a.media_url and SITES[a.site][2] and not host_ok(a.media_url, SITES[a.site][2] + SITES[a.site][1]):
        die(f"--media-url is not on {a.site}")
    record(p, a.file, a, a.media_url or "")


def cmd_fetch(p, a):
    check_source(a)
    hosts = SITES[a.site][2]
    if not hosts: die(f"{a.site} has no direct download; download it in the browser and use 'add'")
    if not host_ok(a.url, hosts): die(f"the file link must be an https link on {', '.join(hosts)}")
    name = os.path.basename(urllib.parse.urlparse(a.url).path) or "clip.mp4"
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name)[-80:]
    if not name.lower().endswith(MEDIA): name += ".mp4"
    out = p.path("assets", "inbox", name)
    with open_url(a.url) as r, open(out + ".part", "wb") as f:
        if not host_ok(r.geturl(), hosts + SITES[a.site][1]): die("the link redirected off the site")
        ct = r.headers.get("Content-Type", "")
        if not ct.startswith(("video/", "image/", "application/octet-stream")): die(f"the link is not a video or picture ({ct})")
        n = 0
        while True:
            b = r.read(1 << 20)
            if not b: break
            n += len(b)
            if n > 3 << 30: die("file bigger than 3 GB; take a smaller size")
            f.write(b)
    os.replace(out + ".part", out); print(f"downloaded {n / 1e6:.1f} MB -> {out}")
    record(p, out, a, a.url)


def cmd_sheet(p, a):
    c = p.clip(a.id); src = os.path.join(p.root, c["file"]); out = p.path("assets", "sheets", a.id + ".jpg")
    if "seconds" not in c:
        shutil.copy2(src, out) if src.lower().endswith((".jpg", ".jpeg")) else subprocess.run([FF, "-y", "-v", "error", "-i", src, out], check=True)
    else:
        n = 16; dur = max(c["seconds"], 0.5)
        vf = f"fps={n / dur:.5f},scale=480:-2,tile=4x4:padding=4:color=black"
        r = subprocess.run([FF, "-y", "-v", "error", "-i", src, "-vf", vf, "-frames:v", "1", "-q:v", "3", out], capture_output=True, text=True)
        if r.returncode: die(r.stderr.strip()[-300:])
    print(f"sheet: {out}\nLook at every frame: SAFETY.md, watermarks, captions, logos, AI glitches. Then approve or reject {a.id}.")


def cmd_approve(p, a):
    c = p.clip(a.id)
    if not os.path.exists(os.path.join(p.root, "assets", "sheets", a.id + ".jpg")): die("make and look at the sheet first (footage.py sheet)")
    if not (a.note or "").strip(): die("--note: say what you checked")
    c.update(status="approved", checked=datetime.datetime.now().isoformat(timespec="seconds"), check_note=a.note); p.save(); print("approved", a.id)


def cmd_reject(p, a):
    c = p.clip(a.id); c.update(status="rejected", checked=datetime.datetime.now().isoformat(timespec="seconds"), check_note=a.why); p.save()
    print("rejected", a.id, "- it stays listed so it is not fetched again")


def cmd_cut(p, a):
    c = p.clip(a.id)
    if c["status"] != "approved": die(f"{a.id} is {c['status']}; only approved clips are cut")
    W, H = map(int, a.size.lower().split("x")); src = os.path.join(p.root, c["file"])
    out = a.out or p.path("assets", "cut", f"{a.id}_{a.start:g}_{a.dur:g}.mp4")
    if "seconds" in c and a.start + a.dur > c["seconds"] + 0.05: die(f"clip is only {c['seconds']} s long")
    vf = f"fps={a.fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,format=yuv420p"
    cmd = [FF, "-y", "-v", "error", "-ss", str(a.start), "-t", str(a.dur), "-i", src, "-vf", vf, "-c:v", "libx264", "-crf", "18",
           "-preset", "medium", "-movflags", "+faststart"]
    cmd += ["-c:a", "aac", "-b:a", "160k"] if a.keep_audio and c.get("has_audio") else ["-an"]
    r = subprocess.run(cmd + [out], capture_output=True, text=True)
    if r.returncode: die(r.stderr.strip()[-300:])
    c.setdefault("used", []).append(os.path.relpath(out, p.root)); p.save(); print("cut", out)



# ---------- YouTube: search anything, download only what its owner licensed for reuse ----------
def yt(args, browser=""):
    if not shutil.which(YT): die("yt-dlp is not installed: pip install -U yt-dlp (and install deno for YouTube: https://deno.com)")
    cmd = [YT, "--no-warnings"] + (["--cookies-from-browser", browser] if browser else []) + args
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode and "not a bot" in r.stderr: die("YouTube asks to confirm you are not a bot: add --browser chrome (uses your own logged-in browser)")
    return r


def cmd_yt_search(p, a):
    q = urllib.parse.quote_plus(a.query)
    url = f"https://www.youtube.com/results?search_query={q}" + ("" if a.all else "&sp=EgIwAQ%3D%3D")   # sp = Creative Commons filter
    r = yt(["--flat-playlist", "-I", f"1:{a.n}", "--print", "%(id)s\t%(duration_string)s\t%(channel)s\t%(title).70s", url], a.browser)
    rows = [l.split("\t") for l in r.stdout.splitlines() if l.count("\t") == 3 and len(l.split("\t")[0]) == 11]
    if not rows: die("nothing found" + (f": {r.stderr.strip()[-200:]}" if r.returncode else ""))
    print(("Creative Commons results" if not a.all else "ALL results (most are NOT free to reuse; only yt-get decides)") + f" for: {a.query}")
    for vid, d, ch, t in rows: print(f"https://youtu.be/{vid}  {d:>6}  {ch[:28]:28}  {t}")
    print("Next: footage.py yt-get URL  (it checks the licence and the channel before downloading)")


def yt_info(url, browser):
    r = yt(["-j", "--skip-download", url], browser)
    if r.returncode: die("cannot read the video: " + r.stderr.strip()[-250:])
    return json.loads(r.stdout.splitlines()[0])


def cmd_yt_get(p, a):
    if not host_ok(a.url, ["youtube.com", "youtu.be"]): die("give a https YouTube link")
    j = yt_info(a.url, a.browser); lic = (j.get("license") or "").lower(); ch = j.get("channel") or j.get("uploader") or ""
    page = j.get("webpage_url") or a.url
    print(f"{j.get('title')}\nchannel: {ch} (verified: {bool(j.get('channel_is_verified'))})  licence: {j.get('license') or 'standard YouTube licence'}")
    if a.own:
        licence, why = "own", "the person says this is their own channel"
    elif "creative commons" in lic:
        if not j.get("channel_is_verified") and not a.owner_checked:
            die("Creative Commons, but from an unverified channel. Many such channels re-upload TV or club footage they do not own, "
                "so their licence is not valid. Use it only if you checked the channel filmed it itself: add --owner-checked \"why\"")
        licence, why = "cc-by", a.owner_checked or "verified channel"
    else:
        die("this video has the standard YouTube licence: its owner did not allow reuse, so it is not downloaded. "
            "Use a Creative Commons video, ask the owner for written permission (then --site permission), or use the link only.")
    out = p.path("assets", "inbox", f"yt_{j['id']}.%(ext)s")
    args = ["-f", "bv*[height<=1080]+ba/b[height<=1080]/b", "--merge-output-format", "mp4", "-o", out, "--print", "after_move:filepath"]
    if a.section: args += ["--download-sections", f"*{a.section}"]
    r = yt(args + [page], a.browser)
    if r.returncode: die("download failed: " + r.stderr.strip()[-250:])
    f = r.stdout.strip().splitlines()[-1]
    a.site, a.page, a.author, a.licence = "youtube", page, ch, licence
    a.licence_name = "CC BY 3.0" if licence == "cc-by" else ""
    a.note = (a.note + "; " if a.note else "") + why
    record(p, f, a, page)


# ---------- Wikimedia Commons: search with the licence and author filled in ----------
def wm_api(params):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    with open_url(u) as r: return json.loads(r.read())


def wm_licence(m):
    n = re.sub(r"<[^>]+>", "", (m.get("LicenseShortName") or {}).get("value", "")).lower()
    if "nc" in n.replace("-", " ").split() or "nd" in n.replace("-", " ").split(): return None
    if n.startswith("cc by-sa") or n.startswith("cc-by-sa"): return "cc-by-sa"
    if n.startswith("cc by") or n.startswith("cc-by"): return "cc-by"
    if n.startswith("cc0"): return "cc0"
    if "public domain" in n or n == "pd": return "public-domain"
    return None


def cmd_wm_search(p, a):
    q = a.query + ("" if a.images else " filetype:video")
    j = wm_api({"action": "query", "generator": "search", "gsrsearch": q, "gsrnamespace": 6, "gsrlimit": a.n, "prop": "imageinfo",
                "iiprop": "url|size|extmetadata"})
    pages = sorted(j.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0))
    if not pages: die("nothing found")
    for pg in pages:
        i = pg["imageinfo"][0]; m = i.get("extmetadata", {}); lic = wm_licence(m)
        who = re.sub(r"<[^>]+>", "", (m.get("Artist") or {}).get("value", ""))[:30]
        print(f"{'OK ' + lic if lic else 'NOT ALLOWED':16} {i.get('size', 0) / 1e6:7.1f} MB  {who:30}  \"{pg['title']}\"")
    print("Next: footage.py wm-get \"File:...\"  (licence and author are filled in)")


def cmd_wm_get(p, a):
    t = a.title if a.title.startswith("File:") else "File:" + a.title
    pg = next(iter(wm_api({"action": "query", "titles": t, "prop": "imageinfo", "iiprop": "url|size|extmetadata"})["query"]["pages"].values()))
    if "imageinfo" not in pg: die("no such file on Wikimedia Commons")
    i = pg["imageinfo"][0]; m = i.get("extmetadata", {}); lic = wm_licence(m)
    if not lic: die(f"licence not allowed: {(m.get('LicenseShortName') or {}).get('value')}")
    if i.get("size", 0) > 3 << 30: die("file bigger than 3 GB")
    a.site, a.licence, a.page = "wikimedia", lic, i["descriptionurl"]
    a.licence_name = re.sub(r"<[^>]+>", "", (m.get("LicenseShortName") or {}).get("value", "")).strip()
    a.author = re.sub(r"<[^>]+>", "", (m.get("Artist") or {}).get("value", "")).strip()[:120] or "Wikimedia Commons contributor"
    a.url = i["url"]; cmd_fetch(p, a)


def cmd_list(p, a):
    for k, c in p.d["clips"].items():
        print(f"{k:8} {c['status']:9} {c['site']:9} {c['licence']:13} {c.get('width', '?')}x{c.get('height', '?')} "
              f"{c.get('seconds', '-')}s  {c['author'][:24]:24} {c['page']}")
    if not p.d["clips"]: print("no clips yet")


def cmd_check(p, a):
    bad = []
    for k, c in p.d["clips"].items():
        if c.get("used") and c["status"] != "approved": bad.append(f"{k}: used but {c['status']}")
        if c["licence"] not in SITES.get(c["site"], (set(),))[0]: bad.append(f"{k}: licence {c['licence']} not allowed for {c['site']}")
        if c["credit_required"] and not c["author"]: bad.append(f"{k}: needs an author for the credit")
        if SITES.get(c["site"], (0, []))[1] and not c["page"]: bad.append(f"{k}: no page link")
        if not os.path.exists(os.path.join(p.root, c["file"])): bad.append(f"{k}: file missing")
    un = [k for k, c in p.d["clips"].items() if c["status"] == "unchecked"]
    if un: print("not looked at yet:", ", ".join(un))
    print("\n".join(bad) if bad else "OK: every used clip is approved, licensed and has its source")
    sys.exit(1 if bad else 0)


def cmd_credits(p, a):
    names = {"pexels": "Pexels", "pixabay": "Pixabay", "mixkit": "Mixkit", "coverr": "Coverr", "wikimedia": "Wikimedia Commons",
             "archive": "Internet Archive", "nasa": "NASA", "esa": "ESA", "youtube": "YouTube", "own": "own footage", "permission": "used with permission"}
    lic = {"cc-by": "CC BY", "cc-by-sa": "CC BY-SA", "cc0": "CC0", "public-domain": "public domain"}
    lines = ["Footage credits", ""]
    for k, c in p.d["clips"].items():
        if c["status"] != "approved" or not c.get("used"): continue
        who = c["author"] or "unknown author"
        l = f"- {who} / {names.get(c['site'], c['site'])}"
        if c.get("licence_name"): l += f", {c['licence_name']}"
        elif c["licence"] in lic: l += f", {lic[c['licence']]}" + (f" ({c['licence_url']})" if c["licence_url"] else "")
        if c["page"]: l += f" - {c['page']}"
        lines.append(l)
    if len(lines) == 2: lines.append("(no clips used yet)")
    out = os.path.join(p.root, "CREDITS.txt"); open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines)); print("written", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    sp = ap.add_subparsers(dest="cmd", required=True)
    def src(s):
        s.add_argument("--site", required=True); s.add_argument("--page", default=""); s.add_argument("--author", default="")
        s.add_argument("--licence", "--license", required=True); s.add_argument("--id"); s.add_argument("--note", default="")
    s = sp.add_parser("add"); s.add_argument("file"); s.add_argument("--media-url", default=""); src(s)
    s = sp.add_parser("fetch"); s.add_argument("url"); src(s)
    sp.add_parser("sheet").add_argument("id")
    s = sp.add_parser("approve"); s.add_argument("id"); s.add_argument("--note", required=True)
    s = sp.add_parser("reject"); s.add_argument("id"); s.add_argument("--why", required=True)
    s = sp.add_parser("cut"); s.add_argument("id"); s.add_argument("--in", dest="start", type=float, required=True)
    s.add_argument("--dur", type=float, required=True); s.add_argument("--size", default="1920x1080"); s.add_argument("--fps", type=int, default=30)
    s.add_argument("--keep-audio", action="store_true"); s.add_argument("--out")
    s = sp.add_parser("yt-search"); s.add_argument("query"); s.add_argument("-n", type=int, default=15)
    s.add_argument("--all", action="store_true", help="also show videos that are not Creative Commons (links only)"); s.add_argument("--browser", default="")
    s = sp.add_parser("yt-get"); s.add_argument("url"); s.add_argument("--section", help="only this part, e.g. 1:05-1:20")
    s.add_argument("--own", action="store_true", help="the person's own channel"); s.add_argument("--owner-checked", default="")
    s.add_argument("--browser", default=""); s.add_argument("--id"); s.add_argument("--note", default="")
    s = sp.add_parser("wm-search"); s.add_argument("query"); s.add_argument("-n", type=int, default=15); s.add_argument("--images", action="store_true")
    s = sp.add_parser("wm-get"); s.add_argument("title"); s.add_argument("--id"); s.add_argument("--note", default="")
    for n in ("list", "check", "credits"): sp.add_parser(n)
    a = ap.parse_args(); p = Project(a.project)
    globals()["cmd_" + a.cmd.replace("-", "_")](p, a)


if __name__ == "__main__":
    main()
