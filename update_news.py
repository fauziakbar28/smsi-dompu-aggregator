import feedparser
import json
import socket

socket.setdefaulttimeout(40)  # server Indo lambat dari US -> kasih waktu lebih

# User-Agent browser (mengatasi blokir firewall)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# Tiap media: coba SEMUA varian URL (WP /feed, WP /rss, Blogger /feeds/posts/default, + www)
feeds = [
    {"name": "Koran Pagi Dompu",    "urls": ["https://koranpagidompu.id/feed/", "https://www.koranpagidompu.id/feed/", "https://koranpagidompu.id/feeds/posts/default?alt=rss"]},
    {"name": "KMBALI1",             "urls": ["https://kmbali1.com/feed/", "https://www.kmbali1.com/feed/", "https://kmbali1.com/feeds/posts/default?alt=rss"]},
    {"name": "Tambora Press",       "urls": ["https://tamborapress.com/feed/", "https://www.tamborapress.com/feed/", "https://tamborapress.com/feeds/posts/default?alt=rss"]},
    {"name": "Kabar Dompu",         "urls": ["https://kabardompu.com/feed/", "https://www.kabardompu.com/feed/", "https://kabardompu.com/feeds/posts/default?alt=rss", "https://kabardompu.com/rss/"]},
    {"name": "Voice Muslim",        "urls": ["https://voicemuslim.com/feed/", "https://www.voicemuslim.com/feed/", "https://voicemuslim.com/feeds/posts/default?alt=rss"]},
    {"name": "Suara Semesta",       "urls": ["https://suarasemesta.com/feed/", "https://www.suarasemesta.com/feed/", "https://suarasemesta.com/feeds/posts/default?alt=rss", "https://suarasemesta.com/rss/"]},
    {"name": "Info Bima",           "urls": ["https://infobima.com/feeds/posts/default?alt=rss", "https://www.infobima.com/feeds/posts/default?alt=rss", "https://infobima.com/feed/"]},
    {"name": "Media Ruang Publik",  "urls": ["https://mediaruangpublik.com/feeds/posts/default?alt=rss", "https://www.mediaruangpublik.com/feeds/posts/default?alt=rss", "https://mediaruangpublik.com/feed/"]},
    {"name": "Koran Prioritas",     "urls": ["https://koran-prioritas.com/feed/", "https://www.koran-prioritas.com/feed/", "https://koran-prioritas.com/feeds/posts/default?alt=rss", "https://koran-prioritas.com/rss/"]},
]

all_news = []
gagal = []

for f in feeds:
    ok = False
    for url in f["urls"]:
        try:
            feed = feedparser.parse(url, agent=UA)   # <-- pakai User-Agent browser
            if feed.entries:
                print(f"[OK] {f['name']}  <-  {url}  ({len(feed.entries)} entri)")
                for e in feed.entries[:12]:
                    summary = (e.get("summary", e.get("description", ""))
                               .replace("<p>", "").replace("</p>", "").replace("<br>", " ")
                               .replace("&nbsp;", " ").strip())[:150]
                    all_news.append({
                        "title": e.title,
                        "link": e.link,
                        "source": f["name"],
                        "date": e.get("published", e.get("updated", "")),
                        "summary": summary + "..."
                    })
                ok = True
                break
        except Exception as ex:
            print(f"[ERR] {f['name']} {url}: {ex}")
    if not ok:
        gagal.append(f["name"])
        print(f"[SKIP] {f['name']}: semua URL gagal / feed kosong")

all_news.sort(key=lambda x: x["date"], reverse=True)
with open("news.json", "w", encoding="utf-8") as fp:
    json.dump(all_news, fp, indent=4, ensure_ascii=False)

print("\n" + "="*55)
print(f"TOTAL BERITA: {len(all_news)}")
print(f"GAGAL ({len(gagal)}): {', '.join(gagal) if gagal else 'TIDAK ADA'}")
print("="*55)
