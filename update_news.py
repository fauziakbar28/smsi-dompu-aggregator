import feedparser
import json
import socket
import re
from urllib.parse import urlparse

socket.setdefaulttimeout(40)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

feeds = [
    {"name": "Koran Pagi Dompu",    "urls": ["https://koranpagidompu.id/feed/", "https://www.koranpagidompu.id/feed/", "https://koranpagidompu.id/feeds/posts/default?alt=rss"]},
    {"name": "KMBALI1",             "urls": ["https://kmbali1.com/feed/", "https://www.kmbali1.com/feed/", "https://kmbali1.com/feeds/posts/default?alt=rss"]},
    {"name": "Tambora Press",       "urls": ["https://tamborapress.com/feed/", "https://www.tamborapress.com/feed/", "https://tamborapress.com/feeds/posts/default?alt=rss"]},
    {"name": "Kabar Dompu",         "urls": ["https://www.kabardompu.com/feeds/posts/default?alt=rss", "https://www.kabardompu.com/feed/", "https://kabardompu.com/feed/", "https://kabardompu.com/rss/"]},
    {"name": "Voice Muslim",        "urls": ["https://voicemuslim.com/feed/", "https://www.voicemuslim.com/feed/", "https://voicemuslim.com/feeds/posts/default?alt=rss"]},
    {"name": "Suara Semesta",       "urls": ["https://www.suarasemesta.com/feeds/posts/default?alt=rss", "https://www.suarasemesta.com/feed/", "https://suarasemesta.com/feed/", "https://suarasemesta.com/rss/"]},
    {"name": "Info Bima",           "urls": ["https://infobima.com/feeds/posts/default?alt=rss", "https://www.infobima.com/feeds/posts/default?alt=rss", "https://infobima.com/feed/"]},
    {"name": "Media Ruang Publik",  "urls": ["https://mediaruangpublik.com/feeds/posts/default?alt=rss", "https://www.mediaruangpublik.com/feeds/posts/default?alt=rss", "https://mediaruangpublik.com/feed/"]},
    {"name": "Koran Prioritas",     "urls": ["https://koran-prioritas.com/feed/", "https://www.koran-prioritas.com/feed/", "https://koran-prioritas.com/feeds/posts/default?alt=rss", "https://koran-prioritas.com/rss/"]},
]

def extract_image(entry, feed_url):
    """Extract gambar dengan multiple fallback"""
    image_url = ''
    
    # 1. Coba media_content (WordPress Jetpack, dll)
    if hasattr(entry, 'media_content') and entry.media_content:
        for m in entry.media_content:
            url = m.get('url', '')
            if url and ('image' in m.get('type', '') or url.endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif'))):
                image_url = url
                break
    
    # 2. Coba media_thumbnail
    if not image_url and hasattr(entry, 'media_thumbnail') and entry.media_thumbnail:
        image_url = entry.media_thumbnail[0].get('url', '')
    
    # 3. Coba enclosure
    if not image_url and hasattr(entry, 'enclosures') and entry.enclosures:
        for e in entry.enclosures:
            url = e.get('href', '') or e.get('url', '')
            if url and 'image' in e.get('type', ''):
                image_url = url
                break
    
    # 4. Coba parse dari content field (WordPress content:encoded)
    if not image_url:
        content = ''
        if hasattr(entry, 'content') and entry.content:
            content = entry.content[0].get('value', '')
        if not content:
            content = entry.get('summary', '') or entry.get('description', '') or ''
        
        # Regex lebih agresif: cari img tag dengan src
        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', content)
        if img_match:
            image_url = img_match.group(1)
        
        # Fallback: cari URL gambar di dalam href yang mengarah ke file gambar
        if not image_url:
            href_match = re.search(r'href=["\']([^"\']+\.(?:jpg|jpeg|png|webp|gif))["\']', content, re.IGNORECASE)
            if href_match:
                image_url = href_match.group(1)
    
    # 5. Validasi dan fix URL
    if image_url:
        # Hapus query string yang aneh (tracking)
        image_url = re.split(r'\?utm_', image_url)[0]
        
        # Jika relative path, gabungkan dengan domain feed
        if image_url.startswith('/'):
            parsed = urlparse(feed_url)
            image_url = f"{parsed.scheme}://{parsed.netloc}{image_url}"
        # Jika tidak ada protocol, tambahkan https://
        elif not image_url.startswith('http'):
            image_url = 'https://' + image_url
    
    return image_url

def extract_category(entry):
    if hasattr(entry, 'tags') and entry.tags:
        for tag in entry.tags:
            term = tag.get('term', '').strip()
            if term and term.lower() not in ['uncategorized', 'tanpa kategori', '']:
                return term
    return 'Umum'

all_news = []
gagal = []

for f in feeds:
    ok = False
    for url in f["urls"]:
        try:
            feed = feedparser.parse(url, agent=UA)
            if feed.entries:
                print(f"[OK] {f['name']}  <-  {url}  ({len(feed.entries)} entri)")
                for e in feed.entries[:15]:
                    summary = (e.get("summary", e.get("description", ""))
                               .replace("<p>", "").replace("</p>", "").replace("<br>", " ")
                               .replace("&nbsp;", " ").strip())[:180]
                    image = extract_image(e, url)
                    category = extract_category(e)
                    all_news.append({
                        "title": e.title,
                        "link": e.link,
                        "source": f["name"],
                        "date": e.get("published", e.get("updated", "")),
                        "summary": summary + "...",
                        "image": image,
                        "category": category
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
print(f"DENGAN GAMBAR: {sum(1 for n in all_news if n['image'])}")
print(f"TANPA GAMBAR: {sum(1 for n in all_news if not n['image'])}")
print(f"GAGAL ({len(gagal)}): {', '.join(gagal) if gagal else 'TIDAK ADA'}")
print("="*55)
