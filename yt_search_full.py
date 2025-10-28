# yt_search_full.py
import argparse
import base64
import csv
import html
import math
import os
import re
import time
from datetime import datetime
from typing import List, Dict

import requests
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# optional pretty terminal output
try:
    from rich.console import Console
    from rich.table import Table
    from rich import box
    RICH_AVAILABLE = True
    console = Console()
except Exception:
    RICH_AVAILABLE = False
    console = None

ISO8601_DURATION_RE = re.compile(
    r'P(?:(?P<days>\d+)D)?T?(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?'
)

def parse_iso8601_duration(d: str) -> int:
    """ISO8601 duration -> total seconds (best-effort)."""
    if not d:
        return 0
    m = ISO8601_DURATION_RE.match(d)
    if not m:
        return 0
    parts = {k: int(v) if v else 0 for k, v in m.groupdict().items()}
    seconds = parts.get('days', 0) * 86400 + parts.get('hours', 0) * 3600 + parts.get('minutes', 0) * 60 + parts.get('seconds', 0)
    return seconds

def seconds_to_hms(s: int) -> str:
    if s is None:
        return ""
    h = s // 3600
    m = (s % 3600) // 60
    sec = s % 60
    if h:
        return f"{h:d}:{m:02d}:{sec:02d}"
    else:
        return f"{m:d}:{sec:02d}"

def safe_int(x):
    try:
        return int(x)
    except Exception:
        return 0

def search_videos(api_key: str, query: str, max_pages: int=None, max_per_page: int=50, start_page_token: str=None):
    youtube = build("youtube", "v3", developerKey=api_key)
    collected = []
    seen = set()
    page_token = start_page_token
    pages_fetched = 0
    try:
        while True:
            req = youtube.search().list(
                q=query,
                part="snippet",
                type="video",
                maxResults=max(1, min(50, int(max_per_page))),
                pageToken=page_token
            )
            resp = req.execute()
            items = resp.get("items", [])
            for it in items:
                vid = it.get("id", {}).get("videoId")
                if not vid:
                    continue
                if vid in seen:
                    continue
                seen.add(vid)
                snip = it.get("snippet", {})
                collected.append({
                    "videoId": vid,
                    "title": snip.get("title", ""),
                    "description": snip.get("description", ""),
                    "channelTitle": snip.get("channelTitle", ""),
                    "publishedAt": snip.get("publishedAt", ""),
                    "thumbnails": snip.get("thumbnails", {}),
                    "url": f"https://www.youtube.com/watch?v={vid}"
                })
            pages_fetched += 1
            if max_pages is not None and pages_fetched >= max_pages:
                break
            page_token = resp.get("nextPageToken")
            if not page_token:
                break
            time.sleep(0.12)
    except HttpError as e:
        print("HTTP error during search:", e)
    return collected, page_token

def fetch_video_stats(api_key: str, video_ids: List[str]) -> Dict[str, Dict]:
    """video_ids up to many -> returns mapping videoId -> stats/details"""
    youtube = build("youtube", "v3", developerKey=api_key)
    out = {}
    # chunk into 50
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i:i+50]
        try:
            resp = youtube.videos().list(
                part="statistics,contentDetails",
                id=",".join(chunk)
            ).execute()
            for v in resp.get("items", []):
                vid = v.get("id")
                stats = v.get("statistics", {})
                content = v.get("contentDetails", {})
                out[vid] = {
                    "viewCount": safe_int(stats.get("viewCount")),
                    "likeCount": safe_int(stats.get("likeCount")),
                    "commentCount": safe_int(stats.get("commentCount")),
                    "duration": content.get("duration"),  # ISO8601
                }
        except HttpError as e:
            print("HTTP error during videos.list:", e)
            # continue for other chunks
    return out

def download_thumbnail(url: str, dest_path: str, timeout=10) -> bool:
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        return True
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        with open(dest_path, "wb") as f:
            f.write(r.content)
        return True
    except Exception as e:
        print("[thumb error]", e)
        return False

def thumbnail_to_datauri(path_or_bytes, is_bytes=False, mime="image/jpeg"):
    try:
        if is_bytes:
            b = path_or_bytes
        else:
            with open(path_or_bytes, "rb") as f:
                b = f.read()
        encoded = base64.b64encode(b).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    except Exception as e:
        print("[thumb->datauri error]", e)
        return None

def write_csv(rows: List[Dict], filename: str):
    fields = ["title","url","channelTitle","publishedAt","viewCount","likeCount","duration_hms","description","videoId"]
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({
                "title": r.get("title",""),
                "url": r.get("url",""),
                "channelTitle": r.get("channelTitle",""),
                "publishedAt": r.get("publishedAt",""),
                "viewCount": r.get("viewCount",0),
                "likeCount": r.get("likeCount",0),
                "duration_hms": r.get("duration_hms",""),
                "description": r.get("description",""),
                "videoId": r.get("videoId","")
            })
    print("[saved]", filename)

def write_html(rows: List[Dict], filename: str, title: str, thumb_embed: bool, thumb_dir: str, thumb_quality: str):
    css = """
    body{font-family:Arial, Helvetica, sans-serif; margin:18px;}
    table{border-collapse:collapse; width:100%;}
    th,td{border:1px solid #ddd; padding:8px; vertical-align:top; text-align:left;}
    th{background:#f7f7f7;}
    td.thumb{width:140px;text-align:center;}
    td.thumb img{max-width:120px; height:auto; display:block; margin:0 auto;}
    td.desc{max-width:600px; white-space:normal; word-wrap:break-word;}
    """
    rows_html = []
    for r in rows:
        vid = r.get("videoId","")
        thumbs = r.get("thumbnails",{})
        chosen = None
        if isinstance(thumbs, dict):
            chosen = thumbs.get(thumb_quality) or thumbs.get("high") or thumbs.get("medium") or thumbs.get("default")
        local_path = os.path.join(thumb_dir, f"{vid}.jpg") if vid else None
        thumb_html = "(no thumb)"
        if thumb_embed:
            datauri = None
            if local_path and os.path.exists(local_path):
                datauri = thumbnail_to_datauri(local_path)
            elif chosen and chosen.get("url"):
                try:
                    resp = requests.get(chosen.get("url"), timeout=8)
                    resp.raise_for_status()
                    datauri = thumbnail_to_datauri(resp.content, is_bytes=True)
                except Exception as e:
                    print("[embed fetch err]", e)
            if datauri:
                thumb_html = f'<a href="{r.get("url")}" target="_blank"><img src="{datauri}" alt="thumb"></a>'
        else:
            src = local_path if (local_path and os.path.exists(local_path)) else (chosen.get("url") if chosen else "")
            if src:
                thumb_html = f'<a href="{r.get("url")}" target="_blank"><img src="{src}" alt="thumb"></a>'

        desc = html.escape(r.get("description","")).replace("\n","<br>")
        rows_html.append(f"""
        <tr>
          <td class="thumb">{thumb_html}</td>
          <td><a href="{r.get('url')}" target="_blank">{html.escape(r.get('title',''))}</a><br><small>{html.escape(r.get('channelTitle',''))}</small></td>
          <td>{r.get('publishedAt','')}</td>
          <td>{r.get('viewCount',0):,}</td>
          <td>{r.get('likeCount',0):,}</td>
          <td>{r.get('duration_hms','')}</td>
          <td class="desc">{desc}</td>
          <td>{r.get('videoId','')}</td>
        </tr>
        """)

    content = f"""<!doctype html>
    <html>
      <head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{css}</style></head>
      <body>
        <h2>{html.escape(title)}</h2>
        <table>
          <thead>
            <tr><th>Thumb</th><th>Title / Channel</th><th>Published</th><th>Views</th><th>Likes</th><th>Duration</th><th>Description</th><th>videoId</th></tr>
          </thead>
          <tbody>
            {''.join(rows_html)}
          </tbody>
        </table>
      </body>
    </html>
    """
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    print("[saved]", filename)

def pretty_print(rows: List[Dict], max_title=60, max_desc=120):
    if RICH_AVAILABLE:
        table = Table(show_header=True, header_style="bold magenta", box=box.SIMPLE)
        table.add_column("Title", overflow="fold", width=max_title//2)
        table.add_column("Channel", width=24)
        table.add_column("Published", width=16)
        table.add_column("Views", justify="right", width=10)
        table.add_column("Likes", justify="right", width=8)
        table.add_column("Duration", width=8)
        table.add_column("videoId", width=12)
        for r in rows:
            table.add_row(
                (r.get("title","")[:max_title] + ("…" if len(r.get("title",""))>max_title else "")),
                r.get("channelTitle",""),
                r.get("publishedAt",""),
                f"{r.get('viewCount',0):,}",
                f"{r.get('likeCount',0):,}",
                r.get("duration_hms",""),
                r.get("videoId","")
            )
        console.print(table)
    else:
        print("Title | Channel | Published | Views | Likes | Duration | videoId")
        print("-"*120)
        for r in rows:
            t = (r.get("title","")[:max_title] + ("…" if len(r.get("title",""))>max_title else ""))
            print(f"{t} | {r.get('channelTitle','')} | {r.get('publishedAt','')} | {r.get('viewCount',0):,} | {r.get('likeCount',0):,} | {r.get('duration_hms','')} | {r.get('videoId','')}")

def main():
    parser = argparse.ArgumentParser(description="YouTube search + stats + thumbnails + sort by popularity")
    # Check for API key in environment variable first
    default_api_key = os.getenv('API_KEY', None)
    parser.add_argument("--api_key", required=default_api_key is None, default=default_api_key,
                       help="YouTube Data API v3 key (or set API_KEY env variable)")
    parser.add_argument("--q", required=True)
    parser.add_argument("--max_pages", type=int, default=1, help="Number of pages to fetch (50 per page max). Use 0 or negative for unlimited until API stops.")
    parser.add_argument("--max_results", type=int, default=None, help="Maximum number of results to keep")
    parser.add_argument("--format", nargs="+", choices=["table","csv","html"], default=["table"], help="Outputs")
    parser.add_argument("--out_prefix", default="yt_search")
    parser.add_argument("--download_thumbs", action="store_true", help="Download thumbnails to local folder")
    parser.add_argument("--embed_thumbs", action="store_true", help="Embed thumbs into HTML as base64 (large file).")
    parser.add_argument("--thumb_dir", default="thumbnails")
    parser.add_argument("--thumb_quality", default="high", help="default/medium/high/maxres")
    parser.add_argument("--sort_by", default="viewCount:desc", help="e.g. viewCount:desc or publishedAt:desc")
    args = parser.parse_args()

    max_pages = None if args.max_pages <= 0 else args.max_pages
    rows, next_token = search_videos(args.api_key, args.q, max_pages=max_pages)
    
    # Limit results if needed
    if args.max_results and len(rows) > args.max_results:
        rows = rows[:args.max_results]
    
    if not rows:
        print("No results.")
        return

    # fetch stats in bulk
    ids = [r["videoId"] for r in rows]
    stats_map = fetch_video_stats(args.api_key, ids)
    for r in rows:
        s = stats_map.get(r["videoId"], {})
        r["viewCount"] = s.get("viewCount", 0)
        r["likeCount"] = s.get("likeCount", 0)
        dur_iso = s.get("duration")
        dur_s = parse_iso8601_duration(dur_iso) if dur_iso else 0
        r["duration_seconds"] = dur_s
        r["duration_hms"] = seconds_to_hms(dur_s)

    # sort
    sort_field, _, direction = args.sort_by.partition(":")
    direction = (direction or "desc").lower()
    reverse = direction == "desc"
    # if sort by viewCount or likeCount or duration_seconds or publishedAt
    if sort_field in ("viewCount", "likeCount", "duration_seconds"):
        rows.sort(key=lambda x: x.get(sort_field, 0), reverse=reverse)
    elif sort_field == "publishedAt":
        # publishedAt may be ISO string; parse loosely
        def parse_dt(s):
            try:
                return datetime.fromisoformat(s.replace("Z","+00:00"))
            except Exception:
                return datetime.min
        rows.sort(key=lambda x: parse_dt(x.get("publishedAt","")), reverse=reverse)
    else:
        # default: no-op
        pass

    # thumbnails
    if args.download_thumbs:
        os.makedirs(args.thumb_dir, exist_ok=True)
        for r in rows:
            vid = r.get("videoId")
            thumbs = r.get("thumbnails", {})
            chosen = None
            if isinstance(thumbs, dict):
                chosen = thumbs.get(args.thumb_quality) or thumbs.get("high") or thumbs.get("medium") or thumbs.get("default")
            if chosen and chosen.get("url"):
                url = chosen.get("url")
                local = os.path.join(args.thumb_dir, f"{vid}.jpg")
                if not os.path.exists(local):
                    ok = download_thumbnail(url, local)
                    if not ok:
                        # try fallback qualities
                        for k in ("high","medium","default"):
                            alt = thumbs.get(k)
                            if alt and alt.get("url"):
                                if download_thumbnail(alt.get("url"), local):
                                    break

    # outputs
    if "table" in args.format:
        pretty_print(rows)

    if "csv" in args.format:
        csv_file = f"{args.out_prefix}.csv"
        write_csv(rows, csv_file)

    if "html" in args.format:
        html_file = f"{args.out_prefix}.html"
        write_html(rows, html_file, title=f"YouTube results for '{args.q}'", thumb_embed=args.embed_thumbs, thumb_dir=args.thumb_dir, thumb_quality=args.thumb_quality)

    if next_token:
        print("Next page token:", next_token)

if __name__ == "__main__":
    main()
