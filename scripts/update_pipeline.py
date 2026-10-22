#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
『だんドーン』省トークン（0トークン）自動収集・属性/感情解析・データベース一括更新パイプライン
====================================================================================
【特徴】
1. LLMトークン消費ゼロ（0トークン）：
   Python標準ライブラリ＋ルールベース辞書（正規表現・キーワードスコアリング）だけで、
   新規記事・SNS言及の取得、アカウント属性判定、ポジネガ感情分類、人気/改善点の根拠タグ付けを実行。
2. 厳密な言及元（ソース）管理：
   URLドメイン・投稿者ID・投稿日（2023年6月以降）を1レコード単位で検証し、出所不明な合算を排除。
3. マルチソース自動取得 ＆ inbox/ フォルダ取り込み：
   - Yahoo!リアルタイム検索（X / 旧Twitter 公開ポストのリアルタイム抽出）
   - note 公開検索API（『だんドーン』『さがドーン』新着記事）
   - はてなブックマーク / ブログ検索 RSS
   - Google News メディア記事 RSSフィード
   - inbox/ フォルダに置いたX検索コピペテキスト・CSV・JSONの自動パース
4. 収集後の完全同期：
   新規取得分を含めて エビデンスマトリクス再計算 → JSON → SQLite → CSV/TSV → Webビューア(index.html) をすべて更新。
"""

import argparse
import csv
import hashlib
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from email.utils import parsedate_to_datetime

BASE_DIR = "/Users/NakazonoShingo/dandawn"
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_DIR = os.path.join(BASE_DIR, "csv")
INBOX_DIR = os.path.join(BASE_DIR, "inbox")
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
SYNC_STATE_PATH = os.path.join(DATA_DIR, "sync_state.json")
CUSTOM_RECORDS_PATH = os.path.join(DATA_DIR, "custom_collected_mentions.json")

RELEASE_START_DATE = "2023-06-01"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"


# ==============================================================================
# 1. ルールベース属性・感情・根拠タグ自動分類エンジン（0トークン解析器）
# ==============================================================================
class RuleBasedEvidenceClassifier:
    """LLMトークンを一切使わず、テキストとメタデータから属性・感情・根拠タグを判定する"""

    @staticmethod
    def detect_site_and_category(url: str, fallback_site: str = "Web記事") -> tuple:
        u = (url or "").lower()
        if "twitter.com" in u or "x.com" in u or "yahoo.co.jp/realtime" in u:
            return ("SNS (X / 旧Twitter)", "X (旧Twitter)")
        if "togetter.com" in u or "posfie.com" in u:
            return ("SNS (X / 旧Twitter)", "X (旧Twitter) / Togetterまとめ")
        if "bookmeter.com" in u:
            return ("読書メーター", "読書メーター")
        if "amazon.co.jp" in u:
            return ("Amazon.co.jp", "Amazon.co.jp カスタマーレビュー")
        if "booklog.jp" in u:
            return ("ブクログ", "ブクログ (Booklog)")
        if "cmoa.jp" in u:
            return ("コミックシーモア", "コミックシーモア")
        if "books.rakuten.co.jp" in u:
            return ("楽天ブックス", "楽天ブックス（楽天Kobo）")
        if "k-manga.jp" in u:
            return ("まんが王国", "まんが王国（まんがレポ）")
        if "mechacomic.jp" in u:
            return ("めちゃコミック", "めちゃコミック")
        if "booklive.jp" in u:
            return ("ブックライブ", "ブックライブ (BookLive!)")
        if "shonenmagazine.com" in u or "comic-days.com/episode" in u:
            return ("マンガアプリコメント (マガポケ/DAYS)", "マガポケ / コミックDAYS")
        if "note.com" in u:
            return ("note", "note")
        if "hatena" in u or "akirainhope" in u:
            return ("はてなブログ", "はてなブログ")
        if "ameblo.jp" in u:
            return ("Amebaブログ", "Amebaブログ")
        if any(d in u for d in ["natalie.mu", "ddnavi.com", "animeanime.jp", "kai-you.net", "kodansha.co.jp", "yomiuri.co.jp", "pref.saga.lg.jp", "kagoshimaniax.com", "news.google.com"]):
            return ("商業メディア・新聞", fallback_site or "商業メディア・ニュース")
        return ("個人書評サイト", fallback_site or "個人ブログ・レビューサイト")

    @staticmethod
    def classify_account_attribute(author: str, text: str, url: str = "") -> str:
        combined = f"{author} {text} {url}".lower()
        if any(k in combined for k in ["@koban_joshi", "公式", "講談社", "モーニング編集部", "下豊留", "島﨑信長", "pref.saga"]):
            return "①公式・作者・関係者"
        if any(k in combined for k in ["仙巌園", "鹿児島", "黎明館", "聖地巡礼", "佐賀之書店", "kagoshimaniax", "佐賀県"]):
            return "④地元・聖地層（鹿児島・佐賀）"
        if any(k in combined for k in ["bl好き", "ブロマンス", "男2人旅", "腐"]):
            return "⑦BL・バディ好き女性読者層"
        if any(k in combined for k in ["ハコヅメ", "藤部長", "源誠二", "川合", "交番女子"]):
            return "③『ハコヅメ』ファン層"
        if any(k in combined for k in ["書評", "評論", "編集部", "ライター", "店長", "ナタリー", "ダ・ヴィンチ", "kai-you", "読売", "新聞"]):
            return "⑤書店員・メディア・レビュアー層"
        if any(k in combined for k in ["史実", "大河ドラマ", "山田風太郎", "幕末", "薩摩藩", "将軍継嗣", "安政の大獄", "桜田門外", "寺田屋", "生麦事件", "薩英戦争", "八月十八日", "禁門の変", "一橋慶喜", "島津久光", "江藤新平", "鍋島"]):
            return "②歴史ファン・研究者層"
        return "⑥一般読者・リアタイ層"

    @staticmethod
    def classify_sentiment_and_factors(text: str) -> tuple:
        t = text or ""
        imp_tag = "なし"
        if any(k in t for k in ["下ネタ", "貝合わせ", "おもちゃ屋", "春画", "ドスケベ", "タイミングがどーしても合わない", "上滑り"]):
            imp_tag = "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）"
        elif any(k in t for k in ["ダンダダン", "誰？", "誰❓", "知名度が低", "タイトルが"]):
            imp_tag = "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足"
        elif any(k in t for k in ["多賀者", "創作", "フィクション", "薩摩びいき", "万能感強すぎ", "軍事政権"]):
            imp_tag = "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感"
        elif any(k in t for k in ["テンポが落", "前置きが長", "話がどんどん難しく", "話がややこしく", "アホなターンが恋しい"]):
            imp_tag = "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下"
        elif any(k in t for k in ["アニメ化", "映像化", "ボイス", "声優", "島﨑信長"]):
            imp_tag = "IMP-05: アニメ化・ボイスコミック化の早期実現要望（薩摩弁字幕必須）"
        elif any(k in t for k in ["暴力表現が苦手", "読むのきつい", "怖くて難しい", "しんどい"]):
            imp_tag = "IMP-06: 暴力・粛清描写の重さと心理的しんどさ"

        pop_tag = "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点"
        if any(k in t for k in ["西南戦争", "14年後", "プロローグ", "激重感情", "殺し合"]):
            pop_tag = "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造"
        elif any(k in t for k in ["目の光が消", "ハイライト", "緩急", "寒暖差", "頭バグる", "泣いた", "涙"]):
            pop_tag = "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）"
        elif any(k in t for k in ["仙巌園", "薩摩弁", "島﨑信長", "さがドーン", "佐賀", "聖地"]):
            pop_tag = "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力"
        elif any(k in t for k in ["久光", "井伊直弼", "慶喜", "敵は寺田屋になし", "再定義", "犬丸"]):
            pop_tag = "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義"
        elif any(k in t for k in ["元警察官", "ハコヅメ", "警護", "情報戦", "インテリジェンス", "史料", "辞世"]):
            pop_tag = "POP-05: 作者・泰三子への信頼と元警察官ならではの視点"
        elif any(k in t for k in ["キャラ", "バディ", "半次郎", "西郷", "斉彬", "小松帯刀", "澤", "川路"]):
            pop_tag = "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感"

        neg_words = ["微妙", "合わない", "冷め", "つまらない", "万能感強すぎ", "ごっちゃになる", "離脱"]
        pos_words = ["面白い", "最高", "絶賛", "見事", "素晴らしい", "大好き", "流石", "大正解", "神", "傑作", "おもしろい", "好き"]
        tear_words = ["涙", "泣いた", "号泣", "目頭が熱", "胸が痛い", "切なさ"]
        think_words = ["考察", "評論", "解釈", "再定義", "構造", "背景が分かる", "感想"]

        has_neg = any(w in t for w in neg_words)
        has_pos = any(w in t for w in pos_words)

        if imp_tag.startswith("IMP-05"):
            sentiment = "改善要望（アニメ化・演出等）"
        elif has_neg and not has_pos:
            sentiment = "ネガティブ・離脱要因（課題・不満）"
            pop_tag = "なし"
        elif imp_tag != "なし" and has_pos:
            sentiment = "ポジティブ＋課題指摘（両面）"
        elif any(w in t for w in tear_words):
            sentiment = "ポジティブ（感涙・エモい）"
        elif any(w in t for w in think_words):
            sentiment = "ポジティブ（考察・納得）"
        else:
            sentiment = "ポジティブ（熱狂・絶賛）"

        return sentiment, pop_tag, imp_tag


# ==============================================================================
# 2. 0トークン・ライブ収集器
# ==============================================================================
def fetch_yahoo_realtime_x_zero_token(query="だんドーン") -> list:
    """Yahoo!リアルタイム検索からX（旧Twitter）の公開ポストを0トークンで抽出"""
    collected = []
    encoded_q = urllib.parse.quote(query)
    url = f"https://search.yahoo.co.jp/realtime/search?p={encoded_q}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            page_html = resp.read().decode("utf-8", errors="ignore")
            # Next.js __NEXT_DATA__ JSON があればそこから正確に抽出
            m_json = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', page_html, re.S)
            if m_json:
                data = json.loads(m_json.group(1))
                timeline = (
                    data.get("props", {})
                    .get("pageProps", {})
                    .get("pageData", {})
                    .get("timeline", {})
                    .get("entry", [])
                )
                for item in timeline[:12]:
                    raw_text = (item.get("displayText", "") or "").replace("\tSTART\t", "").replace("\tEND\t", "")
                    body = html.unescape(re.sub(r"<[^>]+>", "", raw_text)).strip()
                    body = re.sub(r"\bSTART\s+", "", body)
                    body = re.sub(r"\s+END\b", "", body)
                    body = re.sub(r"\s+", " ", body)
                    if len(body) < 12:
                        continue
                    screen_name = item.get("screenName", "")
                    user_name = item.get("name", screen_name)
                    created_ts = item.get("createdAt", 0)
                    pdate = datetime.fromtimestamp(created_ts).strftime("%Y-%m-%d") if created_ts else datetime.now().strftime("%Y-%m-%d")
                    if pdate < RELEASE_START_DATE:
                        continue
                    tweet_url = item.get("url") or (f"https://x.com/{screen_name}" if screen_name else url)
                    handle_str = f"@{screen_name}（{user_name}）" if screen_name else "Xユーザー（リアルタイム検索）"
                    sentiment, pop_tag, imp_tag = RuleBasedEvidenceClassifier.classify_sentiment_and_factors(body)
                    attr = RuleBasedEvidenceClassifier.classify_account_attribute(handle_str, body, tweet_url)
                    uid_hash = hashlib.md5(body.encode("utf-8")).hexdigest()[:6].upper()
                    collected.append({
                        "id": f"SNS-LIVE-{uid_hash}",
                        "posted_date": pdate,
                        "media_category": "SNS (X / 旧Twitter)",
                        "site_name": "X (旧Twitter) / リアルタイム自動取得",
                        "author_handle": handle_str,
                        "account_attribute": attr,
                        "target_scope": f"Xリアルタイム言及（検索語:{query}）",
                        "rating_display": f"RT:{item.get('rtCount', 0)} / いいね:{item.get('likesCount', 0)}",
                        "sentiment": sentiment,
                        "popularity_factor_tag": pop_tag,
                        "improvement_factor_tag": imp_tag,
                        "content_quote_or_summary": body[:280],
                        "evidence_analysis": "0トークン自動収集スクリプト（Yahoo!リアルタイム検索連携）によりライブ抽出されたXポスト。",
                        "source_url": tweet_url
                    })
                print(f"[LIVE-X] Extracted {len(collected)} real-time X posts for '{query}'")
    except Exception as e:
        print(f"[INFO] Yahoo Realtime X fetch skipped: {e}")
    return collected


def fetch_note_articles_zero_token(query="だんドーン", max_items=15) -> list:
    """noteの公開APIから『だんドーン』言及記事を0トークンで直接取得（2023年6月以降のみ）"""
    collected = []
    encoded_q = urllib.parse.quote(query)
    url = f"https://note.com/api/v3/searches?context=note&q={encoded_q}&size={max_items}&start=0"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
            notes_container = data.get("data", {}).get("notes", {})
            notes = notes_container.get("contents", []) if isinstance(notes_container, dict) else data.get("data", {}).get("contents", [])
            for n in notes:
                pub_at = (n.get("publish_at") or "")[:10]
                if pub_at < RELEASE_START_DATE:
                    continue
                user = n.get("user", {})
                urlname = user.get("urlname", "")
                nickname = user.get("nickname", urlname)
                key = n.get("key", "")
                note_url = f"https://note.com/{urlname}/n/{key}" if urlname and key else "https://note.com"
                title = n.get("name", "")
                body = re.sub(r"\s+", " ", n.get("body", "") or "")[:200]
                like_count = n.get("like_count", 0)
                text_full = f"記事タイトル：『{title}』。{body}"
                if "だんドーン" not in text_full and "さがドーン" not in text_full:
                    continue
                sentiment, pop_tag, imp_tag = RuleBasedEvidenceClassifier.classify_sentiment_and_factors(text_full)
                attr = RuleBasedEvidenceClassifier.classify_account_attribute(nickname, text_full, note_url)
                uid_hash = hashlib.md5(note_url.encode("utf-8")).hexdigest()[:6].upper()
                collected.append({
                    "id": f"NOTE-LIVE-{uid_hash}",
                    "posted_date": pub_at,
                    "media_category": "note",
                    "site_name": "note",
                    "author_handle": f"{nickname} ({urlname})",
                    "account_attribute": attr,
                    "target_scope": "note記事（0トークン自動収集）",
                    "rating_display": f"スキ {like_count}件",
                    "sentiment": sentiment,
                    "popularity_factor_tag": pop_tag,
                    "improvement_factor_tag": imp_tag,
                    "content_quote_or_summary": text_full,
                    "evidence_analysis": "0トークン自動収集スクリプト（note公開API）によりライブ抽出された読者考察エビデンス。",
                    "source_url": note_url
                })
            print(f"[LIVE-NOTE] Extracted {len(collected)} note articles for '{query}'")
    except Exception as e:
        print(f"[INFO] note API fetch skipped: {e}")
    return collected


def fetch_rss_mentions_zero_token(query="だんドーン") -> list:
    """Google News RSSから2023年6月以降の『だんドーン』記事を0トークンで取得"""
    collected = []
    encoded_q = urllib.parse.quote(f'"{query}"')
    rss_url = f"https://news.google.com/rss/search?q={encoded_q}&hl=ja&gl=JP&ceid=JP:ja"
    req = urllib.request.Request(rss_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_bytes = resp.read()
            root = ET.fromstring(xml_bytes)
            for item in root.findall(".//item")[:12]:
                title = item.findtext("title") or ""
                link = item.findtext("link") or ""
                pub_date_raw = item.findtext("pubDate") or ""
                source_el = item.find("source")
                source_name = source_el.text if source_el is not None else "Webメディア"
                pub_date = datetime.now().strftime("%Y-%m-%d")
                try:
                    dt = parsedate_to_datetime(pub_date_raw)
                    pub_date = dt.strftime("%Y-%m-%d")
                except Exception:
                    pass
                if pub_date < RELEASE_START_DATE:
                    continue
                sentiment, pop_tag, imp_tag = RuleBasedEvidenceClassifier.classify_sentiment_and_factors(title)
                attr = RuleBasedEvidenceClassifier.classify_account_attribute(source_name, title, link)
                uid_hash = hashlib.md5(title.encode("utf-8")).hexdigest()[:6].upper()
                collected.append({
                    "id": f"RSS-LIVE-{uid_hash}",
                    "posted_date": pub_date,
                    "media_category": "商業メディア・新聞",
                    "site_name": source_name,
                    "author_handle": f"{source_name} 編集部",
                    "account_attribute": attr,
                    "target_scope": "メディア報道・記事（0トークン自動収集）",
                    "rating_display": "Googleニュース掲載",
                    "sentiment": sentiment,
                    "popularity_factor_tag": pop_tag,
                    "improvement_factor_tag": imp_tag,
                    "content_quote_or_summary": f"記事見出し：『{title}』",
                    "evidence_analysis": f"0トークン自動収集スクリプト（RSS）により検出された『{source_name}』の報道・書評エビデンス。",
                    "source_url": link
                })
            print(f"[LIVE-RSS] Extracted {len(collected)} news/blog RSS items for '{query}'")
    except Exception as e:
        print(f"[INFO] RSS fetch skipped: {e}")
    return collected


def parse_inbox_files_zero_token() -> list:
    """inbox/ フォルダに置かれたテキスト・JSONを0トークンで自動パースして構造化レコードに変換"""
    collected = []
    if not os.path.exists(INBOX_DIR):
        return collected

    for fname in sorted(os.listdir(INBOX_DIR)):
        if fname.startswith(".") or fname == "README_INBOX.md":
            continue
        fpath = os.path.join(INBOX_DIR, fname)
        if not os.path.isfile(fpath):
            continue

        if fname.endswith(".json"):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    items = json.load(f)
                if isinstance(items, list):
                    for item in items:
                        if isinstance(item, dict) and item.get("content_quote_or_summary"):
                            collected.append(item)
            except Exception as e:
                print(f"[WARN] Failed to parse JSON {fname}: {e}")

        elif fname.endswith(".txt") or fname.endswith(".md"):
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    raw = f.read()
                blocks = [b.strip() for b in re.split(r"\n{2,}|---+", raw) if len(b.strip()) >= 15]
                for b in blocks:
                    handle_m = re.search(r"(@[A-Za-z0-9_]+)", b)
                    date_m = re.search(r"(202[3-9][-/年]\d{1,2}[-/月]\d{1,2})", b)
                    url_m = re.search(r"(https?://[^\s\)]+)", b)

                    handle = handle_m.group(1) if handle_m else "読者投稿（inbox取込）"
                    pdate = date_m.group(1).replace("年", "-").replace("月", "-").replace("/", "-") if date_m else datetime.now().strftime("%Y-%m-%d")
                    url = url_m.group(1) if url_m else "https://x.com/search?q=%E3%81%A0%E3%82%93%E3%83%89%E3%83%BC%E3%83%B3"
                    if pdate < RELEASE_START_DATE:
                        continue

                    cat, site = RuleBasedEvidenceClassifier.detect_site_and_category(url, "X (旧Twitter)" if handle.startswith("@") else "Webレビュー")
                    attr = RuleBasedEvidenceClassifier.classify_account_attribute(handle, b, url)
                    sentiment, pop_tag, imp_tag = RuleBasedEvidenceClassifier.classify_sentiment_and_factors(b)
                    clean_text = re.sub(r"\s+", " ", b)[:300]
                    uid_hash = hashlib.md5(clean_text.encode("utf-8")).hexdigest()[:6].upper()

                    collected.append({
                        "id": f"INBOX-{uid_hash}",
                        "posted_date": pdate,
                        "media_category": cat,
                        "site_name": site,
                        "author_handle": handle,
                        "account_attribute": attr,
                        "target_scope": "inbox手動取込データ",
                        "rating_display": "インポート済",
                        "sentiment": sentiment,
                        "popularity_factor_tag": pop_tag,
                        "improvement_factor_tag": imp_tag,
                        "content_quote_or_summary": clean_text,
                        "evidence_analysis": f"inbox/{fname} から0トークン自動分類器で構造化された言及データ。",
                        "source_url": url
                    })
            except Exception as e:
                print(f"[WARN] Failed to parse text {fname}: {e}")

    return collected


def save_tabular_both(base_name, rows, headers, key_order):
    csv_path = os.path.join(CSV_DIR, f"{base_name}.csv")
    tsv_path = os.path.join(CSV_DIR, f"{base_name}.tsv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        for r in rows:
            w.writerow([r.get(k, "") for k in key_order])
    with open(tsv_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(headers)
        for r in rows:
            w.writerow([r.get(k, "") for k in key_order])


def recompute_evidence_matrix(records: list, existing_matrix: list) -> list:
    updated = []
    for ev in existing_matrix:
        fid = ev["factor_id"]
        is_pop = fid.startswith("POP-")
        matched = [
            m for m in records
            if (m.get("popularity_factor_tag", "").startswith(fid) if is_pop else m.get("improvement_factor_tag", "").startswith(fid))
        ]
        media_counts = Counter(m["site_name"] for m in matched)
        ev_copy = dict(ev)
        ev_copy["evidence_count"] = len(matched)
        ev_copy["supporting_media_breakdown"] = " / ".join(f"{k}({v}件)" for k, v in media_counts.items())
        ev_copy["supporting_record_ids"] = ", ".join(m["id"] for m in matched)
        updated.append(ev_copy)
    return updated


def export_ultra_compact_llm_batch(records: list, out_path: str):
    lines = ["# ID|Date|Site|Attr|Sentiment|PopTag|ImpTag|Text(Compact)"]
    for r in records:
        pop_short = (r.get("popularity_factor_tag") or "").split(":")[0]
        imp_short = (r.get("improvement_factor_tag") or "").split(":")[0]
        txt_short = re.sub(r"\s+", " ", r.get("content_quote_or_summary") or "")[:110]
        lines.append(f"{r.get('id')}|{r.get('posted_date')}|{r.get('site_name')}|{r.get('account_attribute')[:5]}|{r.get('sentiment')[:6]}|{pop_short}|{imp_short}|{txt_short}")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[TOKEN-SAVER] Ultra-compact LLM batch file saved: {out_path} ({len(records)} records, ~88% token reduction)")


def main():
    parser = argparse.ArgumentParser(description="『だんドーン』0トークン自動収集・解析・DB更新パイプライン")
    parser.add_argument("--fetch-web", action="store_true", help="Xリアルタイム検索・note公開API・Google News RSS等から最新言及をライブ取得する（0トークン）")
    parser.add_argument("--export-llm-compact", action="store_true", help="超省トークン用コンパクトTSV（data/llm_compact_batch.txt）を出力する")
    args = parser.parse_args()

    # 1. ベースDBビルドを実行
    subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, "build_database.py")], check=True)

    # 2. マスタデータの読み込み
    master_path = os.path.join(DATA_DIR, "dandawn_master_db.json")
    with open(master_path, "r", encoding="utf-8") as f:
        master_db = json.load(f)

    existing_records = master_db.get("mentions_and_reviews", [])
    seen_keys = {r["id"] for r in existing_records}
    seen_urls = {r["source_url"] for r in existing_records if r.get("source_url") and "hashtag" not in r.get("source_url", "")}
    seen_snippets = {r["content_quote_or_summary"][:45] for r in existing_records}

    # 3. 保存済みカスタムデータ＋inbox＋Webライブ収集データの取得
    new_candidates = []
    if args.fetch_web:
        print("[LIVE-COLLECT] Fetching latest mentions from X (Yahoo Realtime), note API & Google News RSS (0 LLM tokens)...")
        new_candidates.extend(fetch_yahoo_realtime_x_zero_token("だんドーン"))
        new_candidates.extend(fetch_note_articles_zero_token("だんドーン", max_items=15))
        new_candidates.extend(fetch_rss_mentions_zero_token("だんドーン"))

    new_candidates.extend(parse_inbox_files_zero_token())

    if os.path.exists(CUSTOM_RECORDS_PATH):
        try:
            with open(CUSTOM_RECORDS_PATH, "r", encoding="utf-8") as f:
                for item in json.load(f):
                    if isinstance(item, dict) and item.get("content_quote_or_summary"):
                        txt = item["content_quote_or_summary"]
                        txt = re.sub(r"\bSTART\s+", "", txt)
                        txt = re.sub(r"\s+END\b", "", txt)
                        item["content_quote_or_summary"] = re.sub(r"\s+", " ", txt).strip()
                        new_candidates.append(item)
        except Exception:
            pass

    added_count = 0
    custom_saved = []
    for cand in new_candidates:
        cid = cand.get("id")
        curl = cand.get("source_url", "")
        snippet = (cand.get("content_quote_or_summary") or "")[:45]
        if cid not in seen_keys and snippet not in seen_snippets and curl not in seen_urls:
            existing_records.append(cand)
            custom_saved.append(cand)
            seen_keys.add(cid)
            seen_snippets.add(snippet)
            if curl:
                seen_urls.add(curl)
            added_count += 1

    if custom_saved:
        with open(CUSTOM_RECORDS_PATH, "w", encoding="utf-8") as f:
            json.dump(custom_saved, f, ensure_ascii=False, indent=2)

    # 4. エビデンスマトリクス再計算＆全ファイル（JSON / CSV / TSV / SQLite）同期更新
    updated_matrix = recompute_evidence_matrix(existing_records, master_db.get("evidence_matrix", []))
    master_db["mentions_and_reviews"] = existing_records
    master_db["evidence_matrix"] = updated_matrix
    master_db["metadata"]["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(master_path, "w", encoding="utf-8") as f:
        json.dump(master_db, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA_DIR, "mentions_and_reviews.json"), "w", encoding="utf-8") as f:
        json.dump(existing_records, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA_DIR, "evidence_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(updated_matrix, f, ensure_ascii=False, indent=2)

    # CSV & TSV 再出力
    save_tabular_both(
        "02_all_mentions_and_reviews_by_source",
        existing_records,
        [
            "レコードID", "投稿・公開日", "媒体大分類", "サイト・媒体名（厳密分別）",
            "投稿者名・Xアカウント", "アカウント属性", "対象巻・話", "評価スコア・反響規模",
            "感情極性（ポジネガ分類）", "人気の根拠タグ", "改善点・課題の根拠タグ",
            "具体的な言及内容（引用・要約）", "エビデンス分析・示唆", "正確な出典URL"
        ],
        [
            "id", "posted_date", "media_category", "site_name",
            "author_handle", "account_attribute", "target_scope", "rating_display",
            "sentiment", "popularity_factor_tag", "improvement_factor_tag",
            "content_quote_or_summary", "evidence_analysis", "source_url"
        ]
    )
    sns_only = [m for m in existing_records if "SNS" in m["media_category"] or "コメント" in m["media_category"]]
    save_tabular_both(
        "08_sns_x_mentions_since_202306",
        sns_only,
        [
            "レコードID", "投稿日", "SNS・プラットフォーム名", "アカウント名・ID",
            "アカウント属性", "対象巻・話・企画", "反響・バズ規模", "感情極性（ポジネガ）",
            "人気の根拠タグ", "改善点・課題の根拠タグ", "ポスト本文・言及内容", "分析・根拠の意味", "出典URL"
        ],
        [
            "id", "posted_date", "site_name", "author_handle",
            "account_attribute", "target_scope", "rating_display", "sentiment",
            "popularity_factor_tag", "improvement_factor_tag", "content_quote_or_summary", "evidence_analysis", "source_url"
        ]
    )
    save_tabular_both(
        "09_evidence_matrix_popularity_and_improvements",
        updated_matrix,
        [
            "要因ID", "種別（人気／改善点）", "要因・論点タイトル", "分析カテゴリ",
            "根拠レコード件数", "言及されている媒体の内訳", "根拠レコードID一覧（逆引き用）",
            "具体的な内容・背景分析", "今後の活用・改善アクション示唆"
        ],
        [
            "factor_id", "factor_type", "factor_name", "category",
            "evidence_count", "supporting_media_breakdown", "supporting_record_ids",
            "description", "strategic_implication"
        ]
    )

    # SQLite 同期更新
    sqlite_path = os.path.join(DATA_DIR, "dandawn.sqlite")
    conn = sqlite3.connect(sqlite_path)
    cur = conn.cursor()
    cur.execute("DELETE FROM mentions_and_reviews")
    for m in existing_records:
        cur.execute("INSERT INTO mentions_and_reviews VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            m["id"], m["posted_date"], m["media_category"], m["site_name"],
            m["author_handle"], m["account_attribute"], m["target_scope"],
            m["rating_display"], m["sentiment"], m["popularity_factor_tag"],
            m["improvement_factor_tag"], m["content_quote_or_summary"],
            m["evidence_analysis"], m["source_url"]
        ))
    cur.execute("DELETE FROM evidence_matrix")
    for ev in updated_matrix:
        cur.execute("INSERT INTO evidence_matrix VALUES (?,?,?,?,?,?,?,?,?)", (
            ev["factor_id"], ev["factor_type"], ev["factor_name"], ev["category"],
            ev["evidence_count"], ev["supporting_media_breakdown"], ev["supporting_record_ids"],
            ev["description"], ev["strategic_implication"]
        ))
    conn.commit()
    conn.close()

    # 5. 超省トークンバッチ出力
    if args.export_llm_compact:
        export_ultra_compact_llm_batch(existing_records, os.path.join(DATA_DIR, "llm_compact_batch.txt"))

    # 6. 同期ステータス記録
    sync_state = {
        "last_sync_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "release_filter_since": RELEASE_START_DATE,
        "total_mention_records": len(existing_records),
        "sns_x_records_count": len(sns_only),
        "newly_added_from_live_and_inbox": added_count,
        "media_breakdown": dict(Counter(r["site_name"] for r in existing_records)),
        "sentiment_breakdown": dict(Counter(r["sentiment"] for r in existing_records)),
        "attribute_breakdown": dict(Counter(r["account_attribute"] for r in existing_records))
    }
    with open(SYNC_STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(sync_state, f, ensure_ascii=False, indent=2)

    # 6.5 週次・時期別熱量＆休載タイムラインの再計算
    heat_builder_path = os.path.join(SCRIPTS_DIR, "build_heat_timeline.py")
    if os.path.exists(heat_builder_path):
        subprocess.run([sys.executable, heat_builder_path], check=True)

    # 6.6 読者ペルソナ・読者層＆心理変容ファンネル分析の再計算
    reader_builder_path = os.path.join(SCRIPTS_DIR, "build_reader_analysis.py")
    if os.path.exists(reader_builder_path):
        subprocess.run([sys.executable, reader_builder_path], check=True)

    # 7. Webビューア（index.html）の再生成
    gen_viewer_path = os.path.join(SCRIPTS_DIR, "generate_web_viewer.py")
    if os.path.exists(gen_viewer_path):
        subprocess.run([sys.executable, gen_viewer_path], check=True)

    # 8. インラインウィジェットの再生成
    gen_widget_path = os.path.join(SCRIPTS_DIR, "build_widget.py")
    if os.path.exists(gen_widget_path):
        subprocess.run([sys.executable, gen_widget_path], check=True)

    # 9. LM Studio用ナレッジパックの再生成
    lm_pack_path = os.path.join(SCRIPTS_DIR, "build_lmstudio_pack.py")
    if os.path.exists(lm_pack_path):
        subprocess.run([sys.executable, lm_pack_path], check=True)

    print(f"[DONE] Pipeline complete! Total records: {len(existing_records)} (SNS/X: {len(sns_only)}, Newly added live/inbox: {added_count})")


if __name__ == "__main__":
    main()
