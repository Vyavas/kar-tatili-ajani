"""Konya (Selçuklu, Meram, Karatay) ve Ilgın kar tatili izleyicisi.

Her çalıştırmada kaynakları tarar, yeni bir tatil duyurusu bulursa
Google Takvim'e hemen bildirim veren bir etkinlik ekler.
Görülen duyurular state.json dosyasında tutulur (tekrar bildirim yok).
"""
from __future__ import annotations

import datetime as dt
import email.utils
import hashlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

import config
import gcal

STATE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
TIMEOUT = 20
NEWS_COOLDOWN_HOURS = 6  # aynı haber onlarca sitede çıkar; 6 saatte bir uyarı yeter

QUESTION_PATTERNS = [r"tatil mi", r"var mı", r"olacak mı", r"edilecek mi", r"yapıldı mı",
                     r"yaptı mı", r"geldi mi", r"açıklandı mı", r"son durum"]


def tr_lower(text: str) -> str:
    return text.replace("I", "ı").replace("İ", "i").lower()


def norm(text: str) -> str:
    return re.sub(r"\s+", " ", tr_lower(text or "")).strip()


def has_any(text: str, words) -> bool:
    return any(w in text for w in words)


def has_pattern(text: str, patterns) -> bool:
    return any(re.search(p, text) for p in patterns)


def looks_like_holiday(text: str) -> bool:
    t = norm(text)
    return (has_any(t, config.HOLIDAY_WORDS)
            and has_pattern(t, config.CONTEXT_PATTERNS)
            and not has_any(t, config.EXCLUDE_WORDS))


def covers_target(text: str) -> bool:
    t = norm(text)
    return (has_any(t, config.TARGET_PLACES) or has_any(t, config.WHOLE_PROVINCE)
            or has_pattern(t, config.PROVINCE_PATTERNS))


def fetch(url: str) -> requests.Response:
    r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9"},
                     timeout=TIMEOUT)
    r.raise_for_status()
    if not r.encoding or r.encoding.lower() == "iso-8859-1":
        r.encoding = r.apparent_encoding
    return r


def page_text(url: str) -> str:
    soup = BeautifulSoup(fetch(url).text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def scan_official(src) -> list[dict]:
    soup = BeautifulSoup(fetch(src["url"]).text, "html.parser")
    found, seen_links = [], set()
    debug = bool(os.environ.get("DEBUG"))
    if debug:
        print(f"  [debug] {len(soup.find_all('a'))} bağlantı, sayfa {len(soup.get_text())} karakter")
    for a in soup.find_all("a"):
        title = " ".join(a.get_text(" ", strip=True).split()) or a.get("title", "")
        if debug and re.search(r"tatil|ara ver|kar |eğitim", norm(title)):
            print(f"  [debug] {title[:120]} -> {a.get('href')}")
        if not title or len(title) < 8 or not looks_like_holiday(title):
            continue
        link = urljoin(src["url"], a.get("href") or "")
        if link in seen_links:
            continue
        seen_links.add(link)
        item = {"source": src["name"], "title": title, "link": link, "kind": "resmi"}
        if src.get("scope") == "il":
            # Valilik / İl MEB: duyuru bizim ilçeleri kapsıyor mu?
            try:
                body = page_text(link)
            except Exception as e:  # metin okunamazsa yine de uyar (kaçırmaktansa)
                print(f"  ! {link} okunamadı ({e}); yine de bildirilecek")
                body = ""
            if body and not covers_target(title + " " + body):
                print(f"  - hedef ilçe yok, atlandı: {title}")
                continue
            item["snippet"] = summarize(body)
        found.append(item)
    return found


def summarize(body: str, limit: int = 600) -> str:
    t = body
    m = re.search(r"(?i)(tatil|ara veril)", t)
    if m:
        start = max(0, m.start() - 250)
        t = t[start:start + limit]
    return t[:limit]


def scan_feed(src) -> list[dict]:
    root = ET.fromstring(fetch(src["url"]).content)
    now = dt.datetime.now(dt.timezone.utc)
    found = []
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        desc = BeautifulSoup(it.findtext("description") or "", "html.parser").get_text(" ")
        publisher = (it.findtext("source") or "").strip()
        if publisher:
            # "Başlık - Yeni Meram" gibi yayın adları ilçe adı içerebilir; eşleştirmeden çıkar
            title = re.sub(r"\s+-\s+" + re.escape(publisher) + r"\s*$", "", title)
            desc = desc.replace(publisher, " ")
        link = (it.findtext("link") or "").strip()
        pub = it.findtext("pubDate")
        if pub:
            try:
                age = now - email.utils.parsedate_to_datetime(pub)
                if age > dt.timedelta(hours=config.NEWS_MAX_AGE_HOURS):
                    continue
            except Exception:
                pass
        text = f"{title} {desc}"
        t = norm(text)
        if has_pattern(norm(title), QUESTION_PATTERNS):
            continue  # "okullar tatil mi?" türü başlıklar
        if "konya" not in t and "ılgın" not in t and "ilgın" not in t:
            continue
        if not looks_like_holiday(text) or not covers_target(text):
            continue
        found.append({"source": src["name"], "title": title, "link": link,
                      "kind": "haber", "snippet": desc[:400]})
    return found


def item_id(item) -> str:
    key = item["link"] or item["title"]
    return hashlib.sha1(f"{item['source']}|{key}|{item['title']}".encode()).hexdigest()[:16]


def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_state(state: dict) -> None:
    # sadece son 500 kaydı tut
    seen = state.get("seen", {})
    if len(seen) > 500:
        state["seen"] = dict(sorted(seen.items(), key=lambda kv: kv[1])[-500:])
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


def main() -> int:
    dry = "--dry-run" in sys.argv
    if not dry and not os.environ.get("GOOGLE_REFRESH_TOKEN"):
        print("Google secret'ları henüz eklenmemiş: deneme modunda çalışılıyor (takvime yazılmaz).")
        dry = True
    state = load_state()
    first_run = "seen" not in state
    seen: dict = state.setdefault("seen", {})
    now = dt.datetime.now(dt.timezone.utc)
    now_s = now.isoformat(timespec="seconds")

    sources = [(s, scan_official) for s in config.OFFICIAL_PAGES]
    sources += [(s, scan_feed) for s in config.NEWS_FEEDS]
    for i, url in enumerate(u.strip() for u in os.environ.get("EXTRA_FEEDS", "").splitlines()):
        if url:
            sources.append(({"name": f"Ek akış {i + 1}", "url": url}, scan_feed))

    new_items, errors = [], []
    for src, fn in sources:
        try:
            items = fn(src)
            print(f"✓ {src['name']}: {len(items)} eşleşme")
        except Exception as e:
            errors.append(f"{src['name']}: {e}")
            print(f"✗ {src['name']}: {e}")
            continue
        for item in items:
            iid = item_id(item)
            if iid not in seen:
                seen[iid] = now_s
                new_items.append(item)
                print(f"  + YENİ: {item['title']} ({item['link']})")

    if first_run and not dry:
        print("İlk çalıştırma: mevcut duyurular kaydedildi, sistem çalışıyor bildirimi gönderiliyor.")
        gcal.create_alert(
            "✅ Kar tatili ajanı çalışıyor",
            "Bu bir test bildirimidir. Konya (Selçuklu, Meram, Karatay) ve Ilgın için "
            "kar tatili duyurusu çıkınca bu takvime anında etkinlik düşecek.\n\n"
            f"Şu an sitede görünen eski eşleşme sayısı: {len(new_items)}")
        new_items = []

    # Haberler için bekleme süresi (aynı haber çok sitede çıkıyor)
    last_news = state.get("last_news_alert")
    news_ok = not last_news or now - dt.datetime.fromisoformat(last_news) > dt.timedelta(
        hours=NEWS_COOLDOWN_HOURS)
    official = [x for x in new_items if x["kind"] == "resmi"]
    news = [x for x in new_items if x["kind"] != "resmi"]
    if news and not news_ok and not official:
        print(f"{len(news)} yeni haber var ama son {NEWS_COOLDOWN_HOURS} saatte zaten uyarıldı.")
        news = []

    to_alert = official + news
    if to_alert:
        head = to_alert[0]
        summary = ("❄️ KAR TATİLİ: " if official else "❄️ Kar tatili haberi: ") + head["title"]
        lines = []
        for x in to_alert[:10]:
            lines.append(f"• [{x['source']}] {x['title']}\n  {x['link']}")
            if x.get("snippet"):
                lines.append(f"  {x['snippet'][:300]}")
        desc = "\n".join(lines) + "\n\nKaynak: GitHub kar tatili ajanı"
        if dry:
            print("\n[DENEME] Gönderilecek bildirim:\n" + summary + "\n" + desc)
        else:
            gcal.create_alert(summary[:250], desc)
            if news:
                state["last_news_alert"] = now_s
            print("Takvim bildirimi gönderildi.")
    else:
        print("Yeni tatil duyurusu yok.")

    # GitHub, 60 gün hareketsiz depolarda zamanlanmış görevleri kapatır;
    # günde bir state.json güncellenerek bu önlenir.
    state["last_ok_day"] = now.date().isoformat()
    if not dry:
        save_state(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
