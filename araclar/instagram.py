"""Instagram Reels upload through Meta's API (@littlemapstories).

    python3 araclar/instagram.py yukle  konular/<konu> [video.mp4]   upload only, prints the container id (nothing is posted)
    python3 araclar/instagram.py adres  konular/<konu> <url|file with the url>   upload only, Meta fetches the video from a public link (see below)
    python3 araclar/instagram.py hikaye <video.mp4>            upload a story (60 s at most, no caption), nothing is posted
    python3 araclar/instagram.py durum  <container id>
    python3 araclar/instagram.py yayinla <container id>              POSTS the Reel: only after the user's approval
    python3 araclar/instagram.py sayilar [n]                  views, reach, watch time, skip rate, saves, shares of the last n posts
    python3 araclar/instagram.py yorumlar [n]                 comments and replies under the last n posts (read only)
    python3 araclar/instagram.py cevapla <comment id> "text"  POSTS a reply: only after the user's approval

An unpublished container expires after 24 h, so upload on the day of publishing.
Keys are never read here: the environment's network secrets add them (graph.facebook.com: "Bearer", rupload.facebook.com: "OAuth").
When rupload keeps answering ProcessingFailedError whatever the size (31 Dec 2026, over 100 sends), use `adres`: put the file in vidIQ's storage
(vidiq_video_upload with localFile, run its command, call it again with uploadId) and give Meta the signed videoUrl. It was ready in under two minutes.
The signed link is a key to the file: keep it in a scratch file, never in the repo.
The caption is the INSTAGRAM REELS section of YUKLEME.txt; the cover is the video's first frame.
"""
import json, os, re, subprocess, sys, time
V = "v27.0"
API = f"https://graph.facebook.com/{V}"
NAME = "littlemapstories"


def curl(*args, limit=60):
    r = subprocess.run(["curl", "-sS", "-m", str(limit), *args], capture_output=True, text=True)
    if r.returncode:
        sys.exit("curl: " + r.stderr.strip())
    try:
        return json.loads(r.stdout)
    except ValueError:
        sys.exit("unexpected answer: " + r.stdout[:300])


def ok(d):
    if "error" in d:
        sys.exit("Meta: " + json.dumps(d["error"], ensure_ascii=False)[:500])
    return d


def account():
    for a in ok(curl(f"{API}/me/assigned_instagram_accounts?fields=id,username"))["data"]:
        if a["username"] == NAME:
            return a["id"]
    sys.exit(NAME + " is not connected to this key")


def caption(konu):
    text = open(os.path.join(konu, "YUKLEME.txt"), encoding="utf-8").read()
    m = re.search(r"^INSTAGRAM REELS[^\n]*\n(.+?)\n\s*\nSABIT YORUM", text, re.S | re.M)
    if not m:
        sys.exit("no INSTAGRAM REELS section in YUKLEME.txt")
    return m.group(1).strip()


def status(cid):
    return ok(curl(f"{API}/{cid}?fields=status_code,status"))


def upload(konu, video=None):
    konu = os.path.normpath(konu)
    video = video or os.path.join(konu, "out", os.path.basename(konu) + "_kapakli.mp4")
    size, text = os.path.getsize(video), caption(konu)
    print(f"{video}  {size / 1e6:.1f} MB\n---\n{text}\n---")
    send(video, "--form-string", "media_type=REELS", "--form-string", "caption=" + text)


def from_url(konu, url):
    url = open(url).read().strip() if os.path.exists(url) else url
    c = ok(curl("-X", "POST", f"{API}/{account()}/media", "--form-string", "media_type=REELS", "--form-string", "video_url=" + url,
                "--form-string", "caption=" + caption(konu)))["id"]
    print("container", c, flush=True)
    wait(c)


def story(video):
    send(video, "--form-string", "media_type=STORIES")


def send(video, *fields):
    size = os.path.getsize(video)
    c = ok(curl("-X", "POST", f"{API}/{account()}/media", "--form-string", "upload_type=resumable", *fields))["id"]
    print("container", c, flush=True)
    for attempt in range(1, 21):   # the first send is usually refused (ProcessingFailedError); sending the file again to the same container works; on slow days (30 Dec 2026) it took over ten sends, and a copy under 18 MB passed first
        r = curl("-X", "POST", f"https://rupload.facebook.com/ig-api-upload/{V}/{c}", "-H", "offset: 0", "-H", f"file_size: {size}",
                 "-H", "Content-Type: application/octet-stream", "--data-binary", "@" + video, limit=300)
        print(f"send {attempt}:", json.dumps(r)[:160], flush=True)
        if r.get("success"):
            break
        time.sleep(8)
    wait(c)


def wait(c):
    for _ in range(50):
        s = status(c)
        if s["status_code"] != "IN_PROGRESS":
            break
        time.sleep(6)
    print("container", c, "->", s["status_code"], "|", s.get("status"))
    if s["status_code"] != "FINISHED":
        sys.exit(1)


def publish(cid):
    s = status(cid)
    if s["status_code"] != "FINISHED":
        sys.exit("not ready: " + str(s))
    m = ok(curl("-X", "POST", f"{API}/{account()}/media_publish", "--form-string", "creation_id=" + cid, limit=120))["id"]
    print("posted:", ok(curl(f"{API}/{m}?fields=permalink"))["permalink"])


def posts(n):
    return ok(curl(f"{API}/{account()}/media?fields=id,timestamp,caption,like_count,comments_count&limit={int(n)}"))["data"]


def title(m):
    return (m.get("caption") or "").split("\n")[0][:60]


def numbers(n=24):
    print("time (UTC) | views reach avg_s skip% likes saves shares comments | title")
    for m in posts(n):
        v = {}
        for q in ("views,reach,saved,shares,ig_reels_avg_watch_time", "reels_skip_rate"):   # a missing metric only blanks its own group
            for x in curl(f"{API}/{m['id']}/insights?metric={q}").get("data", []):
                v[x["name"]] = x["values"][0]["value"]
        print(m["timestamp"][:16], "|", v.get("views"), v.get("reach"), round((v.get("ig_reels_avg_watch_time") or 0) / 1000, 1),
              v.get("reels_skip_rate"), m.get("like_count"), v.get("saved"), v.get("shares"), m.get("comments_count"), "|", title(m), flush=True)


def comments(n=24):
    for m in posts(n):
        if m.get("comments_count"):
            print("##", title(m))
            for c in ok(curl(f"{API}/{m['id']}/comments?fields=id,text,username,timestamp,like_count,replies%7Btext,username%7D"))["data"]:
                print(" ", c["id"], c["timestamp"][:16], "@" + c.get("username", "?"), ":", c["text"])
                for a in c.get("replies", {}).get("data", []):
                    print("      -> @" + a.get("username", "?"), ":", a["text"])


def reply(cid, text):
    print("replied:", ok(curl("-X", "POST", f"{API}/{cid}/replies", "--form-string", "message=" + text))["id"])


if __name__ == "__main__":
    jobs = {"yukle": upload, "adres": from_url, "hikaye": story, "durum": lambda c: print(status(c)), "yayinla": publish, "sayilar": numbers, "yorumlar": comments, "cevapla": reply}
    if len(sys.argv) < 2 or sys.argv[1] not in jobs or (len(sys.argv) < 3 and sys.argv[1] not in ("sayilar", "yorumlar")):
        sys.exit(__doc__)
    jobs[sys.argv[1]](*sys.argv[2:])
