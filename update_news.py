import feedparser
import json
import socket

# === PENTING: Batasi waktu tunggu koneksi maks 15 detik (CEGAH HANG) ===
socket.setdefaulttimeout(15)

feeds = [
    {"name": "Koran Pagi Dompu", "url": "https://koranpagidompu.id/feed/"},
    {"name": "KMBALI1", "url": "https://kmbali1.com/feed/"},
    {"name": "Tambora Press", "url": "https://tamborapress.com/feed/"},
    {"name": "Kabar Dompu", "url": "https://www.kabardompu.com/feed/"},
    {"name": "Voice Muslim", "url": "https://voicemuslim.com/feed/"},
    {"name": "Suara Semesta", "url": "https://www.suarasemesta.com/feed/"},
    {"name": "Info Bima", "url": "https://www.infobima.com/feed/"},
    {"name": "Media Ruang Publik", "url": "https://www.mediaruangpublik.com/feed/"},
    {"name": "Koran Prioritas", "url": "https://www.koran-prioritas.com/feed/"}
]

all_news = []
for feed_info in feeds:
    try:
        feed = feedparser.parse(feed_info["url"])
        # Jika feed kosong/rusak, skip ke media berikutnya
        if not feed.entries:
            print(f"[SKIP] {feed_info['name']}: tidak ada entri (timeout/feed mati)")
            continue
        for entry in feed.entries[:15]:
            date_str = entry.get("published", entry.get("updated", ""))
            summary = entry.get("summary", entry.get("description", ""))
            clean_summary = summary.replace('<p>', '').replace('</p>', '').replace('<br>', ' ').replace('&nbsp;', ' ')[:150] + "..."
            all_news.append({
                "title": entry.title,
                "link": entry.link,
                "source": feed_info["name"],
                "date": date_str,
                "summary": clean_summary
            })
        print(f"[OK] {feed_info['name']}: {len(feed.entries[:15])} berita")
    except Exception as e:
        print(f"[ERROR] {feed_info['name']}: {e}")

all_news.sort(key=lambda x: x["date"], reverse=True)

with open("news.json", "w", encoding="utf-8") as f:
    json.dump(all_news, f, indent=4, ensure_ascii=False)
print(f"\nSELESAI! Total {len(all_news)} berita tersimpan ke news.json")
