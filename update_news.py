import feedparser
import json

# Daftar 9 Media SMSI Dompu
feeds = [
    {"name": "Koran Pagi Dompu", "url": "https://koranpagidompu.id/feed/"},
    {"name": "KMBALI1", "url": "https://kmbali1.com/feed/"},
    {"name": "Tambora Press", "url": "https://tamborapress.com/feed/"},
    {"name": "Kabar Dompu", "url": "https://kabardompu.com/feed/"},
    {"name": "Voice Muslim", "url": "https://voicemuslim.com/feed/"},
    {"name": "Suara Semesta", "url": "https://suarasemesta.com/feed/"},
    {"name": "Info Bima", "url": "https://infobima.com/feed/"},
    {"name": "Media Ruang Publik", "url": "https://mediaruangpublik.com/feed/"},
    {"name": "Koran Prioritas", "url": "https://koran-prioritas.com/feed/"}
]

all_news = []
for feed_info in feeds:
    try:
        feed = feedparser.parse(feed_info["url"])
        for entry in feed.entries[:15]: # Ambil 15 berita terbaru per media
            date_str = entry.get("published", entry.get("updated", ""))
            summary = entry.get("summary", entry.get("description", ""))
            # Bersihkan tag HTML dari ringkasan
            clean_summary = summary.replace('<p>', '').replace('</p>', '').replace('<br>', ' ')[:150] + "..."
            
            all_news.append({
                "title": entry.title,
                "link": entry.link,
                "source": feed_info["name"],
                "date": date_str,
                "summary": clean_summary
            })
    except Exception as e:
        print(f"Error fetching {feed_info['name']}: {e}")

# Urutkan dari yang terbaru
all_news.sort(key=lambda x: x["date"], reverse=True)

# Simpan ke file JSON
with open("news.json", "w", encoding="utf-8") as f:
    json.dump(all_news, f, indent=4, ensure_ascii=False)
print("news.json berhasil diperbarui!")
