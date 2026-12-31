"""유튜브의 최근 주일 설교와 교회 블로그의 최근 글을 data 폴더에 저장합니다.

설교는 제목이 [주일메시지]로 시작하는 영상만 고르고, 본문 말씀은 영상 설명란의 '본문 :' 줄에서 읽습니다.
블로그는 관리 화면의 '기본 정보'에 주소를 적었을 때만 읽습니다.
연결되지 않거나 내용이 이상하면 전에 저장한 것을 그대로 둡니다.
"""
import argparse, json, re, sys, time, urllib.error, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
CHANNEL = "UCPfPBDXngTYtHxsA1hLF7nw"  # youtube.com/@lighthouse.seocho
# UULF로 시작하는 목록에는 쇼츠가 빠져 있습니다. 읽지 못하면 채널 전체 목록을 씁니다.
FEEDS = [f"https://www.youtube.com/feeds/videos.xml?playlist_id=UULF{CHANNEL[2:]}",
         f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}"]
NS = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "y": "http://www.youtube.com/xml/schemas/2015"}
clean = lambda s: " ".join((s or "").split())


def get(url, tries=3):
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (feed reader)"}), timeout=20) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            error = e
        except OSError as e:
            error = e
        time.sleep(2 * n)
    raise error


def store(name, value):
    path, text = ROOT / "data" / f"{name}.json", json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8", newline="\n")
    return True


def parse(xml):
    found = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        title = re.match(r"\s*\[\s*주일\s*메시지\s*\]\s*(.+)", e.findtext("a:title", "", NS), re.S)
        vid = e.findtext("y:videoId", "", NS)
        if not title or not re.fullmatch(r"[\w-]{11}", vid):
            continue
        name, _, preacher = title[1].rpartition("_") if "_" in title[1] else (title[1], "", "")
        text = re.search(r"본문\s*[::]\s*(.+)", e.findtext("m:group/m:description", "", NS) or "")
        found.append({"id": vid, "title": clean(name), "info": " · ".join(filter(None, (clean(text[1]) if text else "", clean(preacher))))})
    return found


def thumbnail(vid, path):
    for size in ("maxresdefault", "hqdefault"):
        try:
            data = get(f"https://i.ytimg.com/vi/{vid}/{size}.jpg")
        except urllib.error.HTTPError:
            continue
        if data[:2] == b"\xff\xd8":
            path.write_bytes(data)
            return
    raise ValueError(f"썸네일을 받지 못했습니다: {vid}")


def sermons(feeds, need=3):
    found, problem = [], "설교 영상을 찾지 못했습니다"
    for url in feeds:
        try:
            found = parse(get(url))
        except (OSError, ET.ParseError) as e:
            problem = f"유튜브 목록을 읽지 못했습니다: {e}"
            continue
        if len(found) >= need:
            break
    if len(found) < need:
        raise ValueError(problem)
    found, pics = found[:need], ROOT / "data" / "sermons"
    pics.mkdir(parents=True, exist_ok=True)
    for s in found:
        path = pics / f'sermon-{s["id"]}.jpg'
        if not path.exists():
            thumbnail(s["id"], path)
    changed = store("sermons", found)
    for path in pics.glob("sermon-*.jpg"):
        if path.stem[7:] not in {s["id"] for s in found}:
            path.unlink()
    return changed


def blog_feeds(url):
    """블로그 주소에서 새 글 목록(RSS) 주소를 짐작합니다."""
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.netloc:
        raise ValueError("블로그 주소는 https://로 시작해야 합니다")
    if u.netloc in ("blog.naver.com", "m.blog.naver.com"):
        return [f"https://rss.blog.naver.com/{u.path.strip('/').split('/')[0]}.xml"]
    base = url.split("?")[0].rstrip("/")
    return [url, base + "/rss", base + "/feed"]


def blog(url, need=3):
    if not url:
        return store("blog", [])
    problem = "글 목록을 찾지 못했습니다"
    for feed in blog_feeds(url):
        try:
            root = ET.fromstring(get(feed, 2))
        except (OSError, ET.ParseError) as e:
            problem = str(e)
            continue
        posts = []
        for i in root.iter("item"):
            title, link = clean(i.findtext("title")), clean(i.findtext("link"))
            try:
                when = parsedate_to_datetime(i.findtext("pubDate") or "").date().isoformat()
            except (TypeError, ValueError):
                when = ""
            if title and link.startswith(("https://", "http://")):
                posts.append({"title": title, "link": link, "date": when})
        if root.tag == "rss":
            return store("blog", posts[:need])
    raise ValueError(problem)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", action="append", help="시험용 설교 목록 주소")
    a = ap.parse_args()
    address = (json.loads((ROOT / "content/basic.json").read_text(encoding="utf-8-sig")).get("blog") or "").strip()
    for label, job in (("설교", lambda: sermons(a.feed or FEEDS)), ("블로그 글", lambda: blog(address))):
        try:
            print(f"{label}: " + ("새 내용을 저장했습니다." if job() else "바뀐 것이 없습니다."))
        except (OSError, ValueError) as e:
            print(f"::warning::{label}: 업데이트하지 못해 그대로 두었습니다. {e}")
