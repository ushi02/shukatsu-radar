#!/usr/bin/env python3
"""Fetch rows from a *public* Notion database page (e.g. 魔法のスプレッドシート) as JSON.

Public notion.site pages render client-side, so plain HTML fetchers see an empty
shell. The same data is served anonymously by Notion's internal JSON endpoints
(loadPageChunk -> schema, queryCollection -> rows), which is what this script uses.

Usage:
  python3 -I fetch_notion_db.py URL [--grad 28] [--open] [--deadline-after YYYY-MM-DD]
                                    [--seen FILE ...] [--compact]
                                    [--company-field NAME] [--out FILE]

Output: JSON {"title", "company_field", "deadline_field", "count", "rows"}.
Each row has the database's own column names plus:
  _company   best-guess company name (auto-detected column, see --company-field)
  _notion    URL of the row's Notion page (stable id, good for de-duplication)
Rows are sorted by deadline (rows without a deadline last).

--seen FILE (repeatable) drops rows whose _notion / entry / HP link already appears
anywhere in FILE (a seen-URL list, the openings feed, ...). With --out, the
remaining rows are also printed to stdout one per line, so a caller can review
the new items without reading the JSON file.

Standard library only; Python 3.8+.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
OPEN_STATUSES = {"募集中", "通年", "募集前"}
LINK_FIELDS = ("エントリーはこちらから", "HPリンク")
COMPACT_FIELDS = ("_company", "イベント名", "種別", "締め切り", "募集状況", "対象者", "職種",
                  "実施時期", "場所", "待遇", "選考フロー") + LINK_FIELDS + ("_notion",)
COMPACT_TEXT_LIMIT = 200


def dashed(hex32):
    h = hex32.replace("-", "")
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def post(origin, endpoint, payload, retries=2):
    req = urllib.request.Request(
        f"{origin}/api/v3/{endpoint}",
        data=json.dumps(payload).encode(),
        headers={"content-type": "application/json", "user-agent": UA},
    )
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == retries:
                sys.exit(f"Notion API {endpoint} failed: {e}")
            time.sleep(2 * (attempt + 1))


def unwrap(rec):
    # Notion has served both {"value": {...}} and {"value": {"value": {...}}}
    v = (rec or {}).get("value", {})
    return v.get("value", v) if isinstance(v, dict) else {}


def prop_to_value(raw, ptype):
    if not raw:
        return ""
    if ptype == "date":
        for seg in raw:
            for ann in (seg[1] if len(seg) > 1 else []):
                if ann and ann[0] == "d":
                    return ann[1].get("start_date", "")
        return ""
    return "".join(seg[0] for seg in raw if seg and isinstance(seg[0], str))


def block_to_row(block, schema, coll_id):
    """Convert a page block to {column name: text}, or None if it isn't a usable listing.

    Shared databases collect junk: blank draft rows, and (seen in 2026) a row holding
    one applicant's résumé in properties that are not in the schema. So: keep only
    rows of this collection with a non-empty title, and only columns in the schema.
    """
    parent = block.get("parent_id")
    if parent and parent != coll_id:
        return None
    props = block.get("properties") or {}
    title_key = next((k for k, c in schema.items() if c.get("type") == "title"), None)
    if title_key and not prop_to_value(props.get(title_key), "title").strip():
        return None
    row = {}
    for key, raw in props.items():
        col = schema.get(key)
        if not col or col.get("type") in ("created_time", "last_edited_time", "created_by", "last_edited_by"):
            continue
        row[col.get("name", key)] = prop_to_value(raw, col.get("type")).strip()
    return row if any(row.values()) else None


def guess_company_field(schema, rows):
    """Pick the select/text column whose values most often look like company names."""
    pat = re.compile(r"株式会社|有限会社|合同会社|Inc\.?|Corp|Co\.,|Ltd|K\.K\.|G\.K\.", re.I)
    best, best_hits = None, 0
    for col in schema.values():
        name = col.get("name")
        if col.get("type") not in ("select", "multi_select", "text"):
            continue
        hits = sum(1 for r in rows if pat.search(r.get(name, "") or ""))
        if hits > best_hits:
            best, best_hits = name, hits
    return best if best_hits >= max(5, len(rows) // 10) else None


def matches_grad(target, grad):
    """True if a 対象者 value admits graduation year `grad` (e.g. 28), or sets no year limit."""
    if not target:
        return True
    g = int(grad)
    if any(w in target for w in ("全学年", "学年不問")):
        return True
    if re.search(rf"(?<!\d)(20)?{g:02d}(年(\d{{1,2}}月)?)?卒", target):
        return True
    # "26卒以降" admits every later year
    for m in re.finditer(r"(?<!\d)(?:20)?(\d{2})(?:年(?:\d{1,2}月)?)?卒以降", target):
        if int(m.group(1)) <= g:
            return True
    # Rows that name no graduation year at all (e.g. only 大学院生) are kept
    return not re.search(r"\d{2}(年(\d{1,2}月)?)?卒", target)


def load_seen(paths):
    return "\n".join(open(p, encoding="utf-8").read() for p in paths)


def is_seen(row, seen_text):
    keys = [row.get("_notion")] + [row.get(f) for f in LINK_FIELDS]
    return any(k and k in seen_text for k in keys)


def compact(row):
    out = {}
    for f in COMPACT_FIELDS:
        v = row.get(f, "")
        if v:
            out[f] = v if len(v) <= COMPACT_TEXT_LIMIT else v[:COMPACT_TEXT_LIMIT] + "…"
    return out


def filter_rows(rows, deadline_col, grad=None, open_only=False, deadline_after=None, seen_text=None):
    def keep(r):
        if open_only and r.get("募集状況") and r["募集状況"] not in OPEN_STATUSES:
            return False
        if grad and not matches_grad(r.get("対象者", ""), grad):
            return False
        if deadline_after and deadline_col:
            d = r.get(deadline_col, "")
            if d and d < deadline_after:
                return False
        if seen_text is not None and is_seen(r, seen_text):
            return False
        return True

    kept = [r for r in rows if keep(r)]
    kept.sort(key=lambda r: (r.get(deadline_col) or "9999") if deadline_col else "")
    return kept


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("url")
    ap.add_argument("--grad", help="e.g. 28 -> keep rows whose 対象者 admits 28卒, 全学年, or is empty")
    ap.add_argument("--open", action="store_true", help="keep only 募集中 / 通年 / 募集前 (or empty status)")
    ap.add_argument("--deadline-after", help="YYYY-MM-DD; drop rows whose deadline is earlier")
    ap.add_argument("--seen", action="append", default=[], metavar="FILE",
                    help="drop rows whose links already appear in FILE (repeatable)")
    ap.add_argument("--compact", action="store_true",
                    help=f"keep only the main columns and cut long text to {COMPACT_TEXT_LIMIT} chars")
    ap.add_argument("--company-field", help="override auto-detected company column name")
    ap.add_argument("--out", help="write JSON here instead of stdout")
    a = ap.parse_args()

    u = urllib.parse.urlparse(a.url)
    origin = f"{u.scheme}://{u.netloc}"
    ids = re.findall(r"[0-9a-f]{32}", u.path.replace("-", ""))
    if not ids:
        sys.exit("could not find a 32-hex page id in the URL")
    page_id = dashed(ids[-1])
    view_q = urllib.parse.parse_qs(u.query).get("v", [None])[0]

    chunk = post(origin, "loadPageChunk", {
        "pageId": page_id, "limit": 50, "cursor": {"stack": []},
        "chunkNumber": 0, "verticalColumns": False,
    })
    rm = chunk.get("recordMap", {})
    page = unwrap(rm.get("block", {}).get(page_id))
    coll_id = page.get("collection_id")
    view_ids = page.get("view_ids") or []
    view_id = dashed(view_q) if view_q else (view_ids[0] if view_ids else None)
    if not coll_id or not view_id:
        sys.exit("page is not a database page (no collection_id / view id found)")
    coll = unwrap(rm.get("collection", {}).get(coll_id))
    schema = coll.get("schema", {})
    title = "".join(s[0] for s in coll.get("name") or [[""]])

    res = post(origin, "queryCollection?src=initial_load", {
        "collection": {"id": coll_id},
        "collectionView": {"id": view_id},
        "loader": {
            "type": "reducer",
            "reducers": {"collection_group_results": {"type": "results", "limit": 5000}},
            "searchQuery": "", "userTimeZone": "Asia/Tokyo",
        },
    })
    block_ids = res.get("result", {}).get("reducerResults", {}).get(
        "collection_group_results", {}).get("blockIds", [])
    blocks = res.get("recordMap", {}).get("block", {})

    rows, foreign = [], 0
    for bid in block_ids:
        row = block_to_row(unwrap(blocks.get(bid)), schema, coll_id)
        if row is None:
            foreign += 1
            continue
        row["_notion"] = f"{origin}/{bid.replace('-', '')}"
        rows.append(row)

    cfield = a.company_field or guess_company_field(schema, rows)
    date_cols = [c["name"] for c in schema.values() if c.get("type") == "date"]
    deadline_col = next((c for c in date_cols if "締" in c), date_cols[0] if date_cols else None)
    for r in rows:
        r["_company"] = r.get(cfield, "") if cfield else ""

    seen_text = load_seen(a.seen) if a.seen else None
    rows = filter_rows(rows, deadline_col, a.grad, a.open, a.deadline_after, seen_text)
    if a.compact:
        rows = [compact(r) for r in rows]

    out = {"title": title, "company_field": cfield, "deadline_field": deadline_col,
           "count": len(rows), "rows": rows}
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if not a.out:
        print(text)
        return
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    label = "new rows" if a.seen else "rows"
    print(f"{title}: {len(rows)} {label} -> {a.out} (company field: {cfield}"
          + (f", skipped {foreign} untitled/foreign rows" if foreign else "") + ")")
    if a.seen:
        for r in rows:
            link = next((r.get(f) for f in LINK_FIELDS if r.get(f)), "") or r.get("_notion", "")
            print(" | ".join([r.get(deadline_col, "") if deadline_col else "", r.get("_company", ""),
                              r.get("イベント名", ""), r.get("種別", ""), link]))


if __name__ == "__main__":
    main()
