#!/usr/bin/env python3
"""Check whether job-posting links are still alive before they go into the feed.

Usage:
  python3 -I check_links.py URL [URL ...]
  python3 -I check_links.py --md openings_feed.md          # every [text](url) in a file
  python3 -I check_links.py --md feed.md --json out.json   # also write results

Each link gets one status:
  ok       page loads and shows no "closed" wording
  closed   page loads but says the whole posting is closed / not found (soft 404)
  partial  some "受付終了" wording, e.g. past sessions on a multi-date page; read the
           snippet and decide by hand (often still open for later dates)
  dead     HTTP 404/410, DNS failure, or redirected to a generic top/list page
  unknown  blocked (403/429/anti-bot), timeout, or 5xx; check by hand

Drop `dead` and `closed` rows. For `partial`, read the snippet: drop only if the
round you are listing is the one marked closed. `unknown` stays with a ⚠ note.
Stdlib only.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")

# Wording that means the whole posting is gone even though the server answered 200.
STRONG_PATTERNS = [
    r"(こちら|本|この)の?(求人|募集|ポジション)は(現在)?(募集|掲載|公開|受付)?(を|は)?終了",
    r"(求人|募集)(情報)?が見つかりません", r"ページが見つかりません", r"お探しのページ(は|が)",
    r"指定されたページは存在しません", r"該当する(求人|ページ)はありません", r"存在しないか(、)?削除",
    r"no longer (available|accepting|open)", r"job (is )?(closed|not found)",
    r"position (has been )?(filled|closed)", r"page (was )?not found",
    r"this (job|posting|position) (has )?(expired|been removed)", r"404 not found",
]
# Wording that may refer to only one session/round on a page listing several.
WEAK_PATTERNS = [
    r"募集(は|を)?終了", r"受付(は|を)?終了", r"掲載(は|を)?終了", r"公開(は|を)?終了",
    r"エントリー(受付)?(は|を)?終了", r"応募(受付)?(は|を)?終了", r"締め?切(りました|っております)",
]
STRONG_RE = re.compile("|".join(STRONG_PATTERNS), re.I)
WEAK_RE = re.compile("|".join(WEAK_PATTERNS), re.I)


def snippet(text, m, width=50):
    return text[max(0, m.start() - width):m.end() + 20].strip()


# Host-specific APIs that are more reliable than the JS-rendered page.
WORKABLE_RE = re.compile(r"apply\.workable\.com/([^/]+)/j/([A-Za-z0-9]+)")


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "ja,en;q=0.8",
        "Accept": "text/html,application/json;q=0.9,*/*;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read(400_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
        return r.status, r.geturl(), body


def visible_text(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    return (title.group(1).strip() if title else ""), re.sub(r"\s+", " ", text)


def looks_like_bounce(orig, final):
    """Detail URL redirected to the site root or a bare list page = posting removed."""
    o, f = urllib.parse.urlparse(orig), urllib.parse.urlparse(final)
    if o.netloc == f.netloc and o.path.rstrip("/") == f.path.rstrip("/"):
        return False
    o_depth = len([p for p in o.path.split("/") if p])
    f_depth = len([p for p in f.path.split("/") if p])
    has_id = bool(re.search(r"\d{3,}|[A-Za-z0-9_-]{12,}", o.path + o.query))
    return has_id and f_depth < o_depth and f_depth <= 1


def check(url):
    res = {"url": url, "status": "unknown", "http": None, "final": None, "reason": ""}
    try:
        m = WORKABLE_RE.search(url)
        if m:
            api = f"https://apply.workable.com/api/v1/accounts/{m.group(1)}/jobs/{m.group(2)}"
            try:
                code, _, body = fetch(api)
                data = json.loads(body)
                res.update(http=code, final=url)
                if data.get("state") and data["state"] != "published":
                    res.update(status="closed", reason=f"workable state={data['state']}")
                else:
                    res.update(status="ok", reason=f"workable: {data.get('title', '')[:60]}")
                return res
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    res.update(status="dead", http=404, reason="workable API 404")
                    return res
                # fall through to the normal page fetch
        code, final, body = fetch(url)
        res.update(http=code, final=final)
        title, text = visible_text(body)
        body_text = text[:30000]
        # Closed wording in the <title>, or strong wording anywhere, = whole page closed.
        strong = STRONG_RE.search(title) or WEAK_RE.search(title) or STRONG_RE.search(body_text)
        weak = WEAK_RE.search(body_text)
        if looks_like_bounce(url, final):
            res.update(status="dead", reason=f"redirected to {final}")
        elif strong:
            res.update(status="closed", reason=f"page says: {snippet(strong.string, strong)}")
        elif weak:
            res.update(status="partial", reason=f"…{snippet(body_text, weak)}")
        elif len(text) < 300 and not title:
            res.update(status="unknown", reason="empty page (JS-rendered?)")
        else:
            res.update(status="ok", reason=title[:80])
    except urllib.error.HTTPError as e:
        res["http"] = e.code
        if e.code in (404, 410):
            res.update(status="dead", reason=f"HTTP {e.code}")
        else:
            res.update(status="unknown", reason=f"HTTP {e.code}")
    except urllib.error.URLError as e:
        r = str(e.reason)
        dns = "nodename" in r or "Name or service" in r or "getaddrinfo" in r
        res.update(status="dead" if dns else "unknown", reason=r[:80])
    except Exception as e:  # timeouts, decode errors
        res.update(status="unknown", reason=f"{type(e).__name__}: {str(e)[:60]}")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--md", action="append", default=[], help="markdown file to scan for links")
    ap.add_argument("--json", help="write results to this file")
    ap.add_argument("--only-bad", action="store_true", help="print only dead/closed/unknown")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()

    urls = list(a.urls)
    for path in a.md:
        with open(path, encoding="utf-8") as f:
            urls += re.findall(r"\]\((https?://[^)\s]+)\)", f.read())
    urls = list(dict.fromkeys(urls))
    if not urls:
        sys.exit("no URLs given")

    with ThreadPoolExecutor(a.workers) as ex:
        results = list(ex.map(check, urls))

    for r in results:
        if a.only_bad and r["status"] == "ok":
            continue
        print(f"{r['status']:7} {r['http'] or '-':>4}  {r['url']}  | {r['reason']}")
    counts = {s: sum(r["status"] == s for r in results) for s in ("ok", "partial", "closed", "dead", "unknown")}
    print("summary:", " ".join(f"{k}={v}" for k, v in counts.items()), file=sys.stderr)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
