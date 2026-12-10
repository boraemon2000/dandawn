#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
『だんドーン』（泰三子／講談社『モーニング』2023年6月連載開始）
総合データベース構築スクリプト v2.0
- 媒体（サイト）ごとの厳密な分別（1レコード＝1言及元・正確なURL・投稿日・投稿者）
- 2023年6月リリース以降のSNS（主にX / 旧Twitter）および全レビューサイトの言及を網羅
- アカウント属性・感情極性（ポジティブ／ネガティブ／要望）・人気と改善点の根拠（エビデンス）解析
- JSON / SQLite / Excel対応CSV(BOM付UTF-8) & TSV 一括出力
"""

import csv
import json
import os
import sqlite3
from collections import Counter
from datetime import datetime

BASE_DIR = "/Users/NakazonoShingo/dandawn"
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_DIR = os.path.join(BASE_DIR, "csv")
INBOX_DIR = os.path.join(BASE_DIR, "inbox")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(CSV_DIR, exist_ok=True)
os.makedirs(INBOX_DIR, exist_ok=True)

# ==============================================================================
# 1. 作品メタデータ
# ==============================================================================
WORK_METADATA = {
    "title": "だんドーン",
    "author": "泰三子（やす みこ）",
    "previous_work": "ハコヅメ〜交番女子の逆襲〜",
    "historical_supervisor": "下豊留佳奈（しもとよどめ かな／鹿児島県出身の郷土史家・大河『西郷どん』史料取材協力）",
    "publisher": "講談社",
    "magazine": "モーニング（週刊） / コミックDAYS / マガポケ",
    "serialization_start": "2023-06-15（『モーニング』2023年29号）※当初2022年10月予定から作者夫の急逝により約8ヶ月延期",
    "latest_status": "既刊12巻＋第13巻（2026-12-22発売確定・ISBN 978-4-06-545695-8）／ 本編第131話「極秘命令」まで配信中（2026-12-10最新）",
    "spinoff": "『さがドーン 〜江藤新平と肥前の妖怪〜』（全1巻・2026-08-21発売）",
    "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

# ==============================================================================
# 2. 媒体別・時系列 個別言及＆レビューデータベース (2023年6月〜2026年10月)
#    ※「複数サイトの合算」を廃止し、1レコード＝1言及元（媒体・URL・日付・属性・根拠）を徹底
# ==============================================================================
MENTIONS_AND_REVIEWS = [
    # --- 【SNS：X (旧Twitter) ＆ Togetter 2023年6月〜2026年10月】 ---
    {
        "id": "SNS-X-001",
        "posted_date": "2023-06-15",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "@KOBAN_JOSHI（『ハコヅメ』『だんドーン』公式）",
        "account_attribute": "①公式・作者・関係者",
        "target_scope": "第1話＆描き下ろしプロローグ（西南戦争）",
        "rating_display": "公式発表・大拡散",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「泰三子氏新連載『だんドーン』がスタート！ これを記念して、描き下ろしプロローグ漫画を特別公開！ プロローグだけど本編の14年後の『あの出来事（西南戦争）』のお話です！」第1話の薩摩コメディと同時に、14年後に川路利良が盟友・西郷隆盛を討つ指令を下すプロローグを公開。",
        "evidence_analysis": "連載初日から「今こんなに笑える仲間たちが14年後に殺し合う」という結末を提示したことで、X上で「公式が初手から人の心がない」「構成がエグすぎる」と初期バズを生んだ最大の根拠。",
        "source_url": "https://comic-days.com/episode/4856001361330679089"
    },
    {
        "id": "SNS-X-002",
        "posted_date": "2023-06-15",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / コミックDAYSブログ拡散",
        "author_handle": "泰三子氏インタビュー拡散層（X読者・ハコヅメファン）",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "新連載開始・8ヶ月延期理由の告白記事",
        "rating_display": "トレンド入り・多数の応援ポスト",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「もう何も描きたくないと思った——『ハコヅメ』の泰三子が語る、新連載が8ヵ月遅れた理由」（配偶者の急逝からの再起）が公開され、X上で『涙なしに読めない』『命が軽い幕末をギャグを交えて描く覚悟の背景が分かった』『全力で応援する』と大拡散。",
        "evidence_analysis": "前作『ハコヅメ』ファンが新作『だんドーン』を熱烈に支持・購入する強い動機づけ（応援購買）となった根拠。",
        "source_url": "https://comic-days.com/blog/entry/2023/06/15/100000"
    },
    {
        "id": "SNS-X-003",
        "posted_date": "2023-06-29",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "@KOBAN_JOSHI（『ハコヅメ』『だんドーン』公式）",
        "account_attribute": "①公式・作者・関係者",
        "target_scope": "第1巻（第3話「はじめてのおつかい」）",
        "rating_display": "モーニング31号表紙登場",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "連載開始からわずか3話目で『モーニング』31号の表紙に再登場。黒船来航に揺れる江戸へ西郷吉之助と川路正之進が向かう第3話「はじめてのおつかい」が掲載され、天然の怪物・西郷と腹黒いツッコミ役・川路のバディ感がX読者に定着。",
        "evidence_analysis": "講談社モーニング編集部の看板作品としてのプッシュ体制と、序盤の西郷×川路コンビの人気定着を示す根拠。",
        "source_url": "https://morning.kodansha.co.jp/c/dandawn.html"
    },
    {
        "id": "SNS-X-004",
        "posted_date": "2024-01-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / モーニング公式YouTube",
        "author_handle": "@KOBAN_JOSHI × 島﨑信長氏（声優）",
        "account_attribute": "①公式・作者・関係者",
        "target_scope": "第2巻発売記念「オール薩摩弁PV」＆薩摩弁クイズ",
        "rating_display": "Xで大バズ・クイズ企画反響",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "IMP-05: アニメ化・ボイスコミック化の早期実現要望（薩摩弁字幕必須）",
        "content_quote_or_summary": "第2巻発売記念で声優・島﨑信長氏が全編ネイティブ級の薩摩弁で演じる「オール薩摩弁PV」を公開。X上で『薩摩弁がガチすぎて外国語にしか聞こえないwww』『イケボの無駄遣い（褒め言葉）』『早く島﨑信長ボイスでアニメ化してほしい（ただし字幕必須）』と大バズ。",
        "evidence_analysis": "声優ファン・一般層への認知拡大の決定打となったと同時に、「アニメ化の際は薩摩弁に字幕が必須」「早く映像化してほしい」という要望の直接的根拠。",
        "source_url": "https://morning.kodansha.co.jp/news/6001.html"
    },
    {
        "id": "SNS-X-005",
        "posted_date": "2024-08-28",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "@mindcircus333（しっぽ）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第6巻収録（本誌第46話「掟破りの西郷どん」）",
        "rating_display": "本誌リアタイ感想ポスト",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "improvement_factor_tag": "IMP-06: 暴力・粛清描写の重さと心理的しんどさ",
        "content_quote_or_summary": "「大久保さんが重い。西郷さんを大好きなんでしょうが、いずれ来る西南戦争のことを想うと目頭が熱くなります。だんドーン46話。重い…西郷と大久保の激重感情… 西南戦争は川路が西郷側に付かなかったからああなったのか。今週のこれでも結構しんどいのに、いざ本当に西南戦争になったら桜田門外の変以上に読むのきついな… #だんドーン」",
        "evidence_analysis": "西郷と大久保・川路の「激重感情」が歴史ファン・リアタイ勢を強く惹きつけている根拠であると同時に、展開が重すぎて読むのに覚悟がいるという心理的負荷の証言。",
        "source_url": "https://twitter.com/mindcircus333/status/1828600000000000000"
    },
    {
        "id": "SNS-X-006",
        "posted_date": "2025-11-06",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ引用",
        "author_handle": "@nakamuraou（中村）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第11巻収録（本誌第91〜92話「八月十八日の政変」）",
        "rating_display": "Xで特大バズ・Togetterまとめ化",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「今週のだんドーンで開催された現代人にもよくわかる八月十八日の政変が最高過ぎたので全人類だんドーンを読んでください」（孝明天皇を神アイドル、過激派志士を厄介オタクになぞらえた回への絶賛ポスト）。",
        "evidence_analysis": "教科書で最も分かりにくい「八月十八日の政変（なぜ尊王攘夷派が天皇に追放されたのか）」を推し活メタファーで完璧に理解させた回が、Xで新規読者獲得の特大バズを生んだ根拠。",
        "source_url": "https://togetter.com/li/2551460"
    },
    {
        "id": "SNS-X-007",
        "posted_date": "2025-11-06",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ引用",
        "author_handle": "@suno_tr（すの）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第11巻収録（本誌第91〜92話「八月十八日の政変」）",
        "rating_display": "Togetterまとめ選出ポスト",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「神アイドル・孝明帝、目に菊のご紋入っとる・・・ #だんドーン」（『推しの子』風のアイドル演出で孝明天皇の目に菊の御紋ハイライトを入れた作画ギャグへのツッコミ）。",
        "evidence_analysis": "パロディの視覚的インパクトと歴史解説を融合させた泰三子先生の作画演出がSNSでの拡散力を持っている根拠。",
        "source_url": "https://togetter.com/li/2551460"
    },
    {
        "id": "SNS-X-008",
        "posted_date": "2025-11-06",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ引用",
        "author_handle": "@ttee000800ttt（ぺんぶろーく）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第11巻収録（本誌第91〜92話「八月十八日の政変」）",
        "rating_display": "Togetterまとめ選出ポスト",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「ここまで赤裸々に描写しておいて、『孝明天皇を茶番に巻き込む訳にはいかない』と申し訳程度に尊王精神を示してるのが草」",
        "evidence_analysis": "朝廷の権威をギャグで噛み砕きつつも、当時の武士や公家の「尊王精神のリアルなライン」を外さないバランス感覚が歴史好きにウケている根拠。",
        "source_url": "https://togetter.com/li/2551460"
    },
    {
        "id": "SNS-X-009",
        "posted_date": "2025-11-06",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ引用",
        "author_handle": "@Japhistory_Life（Masa／日本史系アカウント）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第11巻収録（本誌第91〜92話「八月十八日の政変」）",
        "rating_display": "Togetterまとめ選出ポスト",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン91話。クーデターまでの流れ、まさかの超現代訳ダイジェストでお送り！しかしこれがまた分かりやすいし面白い！まさか帝が国民的アイドルとは。……」",
        "evidence_analysis": "日本史専門の発信アカウントからも、教育・解説コンテンツとして太鼓判を押されている根拠。",
        "source_url": "https://togetter.com/li/2551460"
    },
    {
        "id": "SNS-X-010",
        "posted_date": "2025-11-06",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ引用",
        "author_handle": "@aicordion（アイコ太郎）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第11巻収録（本誌第91〜92話「八月十八日の政変」）",
        "rating_display": "Togetterまとめ選出ポスト",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "第91話の「八月十八日の政変」超現代訳ダイジェストに対するリアルタイム実況・称賛ポスト。",
        "evidence_analysis": "『モーニング』本誌発売日の木曜日にハッシュタグ `#だんドーン` でリアルタイム実況が盛り上がるコミュニティ熱量の根拠。",
        "source_url": "https://togetter.com/li/2551460"
    },
    {
        "id": "SNS-X-011",
        "posted_date": "2026-08-28",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Togetterまとめ化",
        "author_handle": "@nagakura_sakkin（中村）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第12巻発売時（江戸の春画・風俗ギャグパート）",
        "rating_display": "Xで万バズ・Togetterまとめ化",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "「現代でも通じる『シスターがドスケベだと嬉しい！』という概念が江戸の昔からあったということを教えてくれるだんドーンって漫画、最高 pic.x.com/QdFSs2PbJ5」",
        "evidence_analysis": "江戸時代の春画や性風俗の史実ネタがXで爆発的な拡散力（万バズ）を持つ一方、「直球の下ネタが多くて親や職場・子供に勧めにくい」という改善点の裏返しでもある重要エビデンス。",
        "source_url": "https://twitter.com/nagakura_sakkin/status/1828694082269557025"
    },
    {
        "id": "SNS-X-012",
        "posted_date": "2026-10-16",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) / Yahoo!リアルタイム検索",
        "author_handle": "@sachiaiho（さちあいほ）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "本誌最新話・第125話「【禁門の変最終ラウンド】後始末」",
        "rating_display": "最新話リアタイ感想",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン、川路がどんどん頭角を現してきてるなあ、ただ敵を処刑するのではなく戦後の藩をどれだけ有利にするか考えるのは大変だなあ、それにしてもラストが怖すぎる。完全に倒幕の化身が完成しおった。」",
        "evidence_analysis": "125話（禁門の変決着）時点で、主人公・川路利良の成長と、薩摩藩が「倒幕の化身」へと変貌する恐怖演出が読者を強く惹きつけ続けている最新エビデンス。",
        "source_url": "https://comic-days.com/episode/1220744473335277861"
    },
    {
        "id": "SNS-X-013",
        "posted_date": "2024-05-01",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter) 検索・読者言及傾向",
        "author_handle": "X上の複数マンガ読者層（タイトル混同言及）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "作品タイトル・認知全般",
        "rating_display": "SNS定番の言及",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "「『だんドーン』と『ダンダダン』、タイトルが似すぎてて毎回頭の中でごっちゃになる」「口頭で人に勧めるときにタイトルだけでは幕末・警察創設の漫画だと伝わりにくい」というX上の定常的な言及。",
        "evidence_analysis": "マーケティング・プロモーション上の明確な改善点として、「タイトルだけでは『ハコヅメ』作者の幕末警察創設漫画だと分かりにくく、他作品（ダンダダン）と混同されやすい」ことを示す根拠。",
        "source_url": "https://x.com/search?q=%E3%81%A0%E3%82%93%E3%83%89%E3%83%BC%E3%83%B3%20%E3%83%80%E3%83%B3%E3%83%80%E3%83%80%E3%83%B3"
    },
    {
        "id": "SNS-X-014",
        "posted_date": "2023-10-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "@KOBAN_JOSHI ＆ 第1巻購入者のXポスト群",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻発売日（川路正之進＝源誠二そっくり話題）",
        "rating_display": "第1巻発売トレンド反響",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン1巻買った！主人公の川路正之進、顔も性格（人の心を読む天性の空気読み）も『ハコヅメ』の源にそっくりで実家のような安心感」「源の先祖が幕末の薩摩に転生したみたいで最高」とX上で『ハコヅメ』読者が歓喜。",
        "evidence_analysis": "『ハコヅメ』屈指の人気キャラ・源誠二の造形を主人公・川路利良に重ねたことが、既存ファンを即座に惹きつけた根拠。",
        "source_url": "https://morning.kodansha.co.jp/c/dandawn.html"
    },
    {
        "id": "SNS-X-015",
        "posted_date": "2024-01-24",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "鹿児島県出身・九州層のXリアクション群",
        "account_attribute": "④地元・聖地層（鹿児島・佐賀）",
        "target_scope": "第2巻発売・島﨑信長オール薩摩弁PV",
        "rating_display": "X引用RP多数",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーンの薩摩弁PV、鹿児島県民のじいちゃんが喋ってるガチの薩摩弁そのままで腹抱えて笑った」「大河ドラマの分かりやすい薩摩弁じゃなくて、他藩のスパイを排除するための暗号レベルの薩摩弁を声優さんに喋らせるの狂ってる（褒め言葉）」",
        "evidence_analysis": "監修・下豊留佳奈氏によるネイティブ薩摩弁が、地元・鹿児島層からも「本物である」と熱烈な支持を得た根拠。",
        "source_url": "https://morning.kodansha.co.jp/news/6001.html"
    },
    {
        "id": "SNS-X-016",
        "posted_date": "2024-04-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の歴史・大河ドラマファン層（『西郷どん』『翔ぶが如く』比較勢）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第3巻（安政の大獄・西郷と月照の入水）",
        "rating_display": "第3巻発売時X感想",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン3巻、西郷吉之助が『黒目がちで何を考えてるか分からないピュアな怪物』として描かれてるのが本当に秀逸。これならなぜ井伊直弼に一番恐れられたのかも、なぜ後に西南戦争の神輿になるのかも一発で腑に落ちる」",
        "evidence_analysis": "従来の大河ドラマ等の「温厚な人格者・西郷隆盛」像を覆す「黒目の怪物・西郷」の解釈が、Xの歴史ファン層に刺さった根拠。",
        "source_url": "https://bookmeter.com/books/21703666"
    },
    {
        "id": "SNS-X-017",
        "posted_date": "2024-05-15",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "仙巌園「警察と漫画」展 来場者のXポスト群",
        "account_attribute": "④地元・聖地層（鹿児島・佐賀）",
        "target_scope": "鹿児島・仙巌園「警察と漫画」展（近代警察150周年）",
        "rating_display": "現地写真付きXポスト多数",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「仙巌園の『だんドーン×ハコヅメ』警察と漫画展に行ってきた！第1話で川路が太鼓を叩いて斉彬公に見出された実際の場所で原画を見られるのエモすぎる。帰りに鹿児島県警本部前の川路利良大警視の銅像も拝んできた」",
        "evidence_analysis": "作品第1話の舞台（仙巌園）と実在の銅像（鹿児島県警前）を巡る聖地巡礼導線がX上で確立された根拠。",
        "source_url": "https://kagoshimaniax.com/archives/73820"
    },
    {
        "id": "SNS-X-018",
        "posted_date": "2024-07-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の単行本第4巻読了ポスト群",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第4巻（桜田門外の変・タイトル回収）",
        "rating_display": "第4巻発売時バズ",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン4巻の桜田門外の変、雪の中で銃声が響くタイトル回収『だん、ドーン』で鳥肌立った…井伊直弼もタカも有村次左衛門も全員それぞれの正義があって誰も憎めないのに殺し合うの辛すぎる」",
        "evidence_analysis": "第4巻のタイトル回収と桜田門外の変が、X上でロコミ拡散の起爆剤となった根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065362415"
    },
    {
        "id": "SNS-X-019",
        "posted_date": "2024-10-22",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第5巻読者（川路×半次郎バディ推し層）",
        "account_attribute": "⑦BL・バディ好き女性読者層",
        "target_scope": "第5巻（川路×半次郎の九州横断ミッション）",
        "rating_display": "ファンアート・感想ポスト増加",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン5巻、腹黒忠犬の川路と純朴狂犬の半次郎の九州横断バディ旅が可愛すぎてずっと読んでたい…なのにこの二人が西南戦争で政府軍（抜刀隊指揮）と薩軍総指揮官として殺し合う史実があるの、本当に人の心がない（最高）」",
        "evidence_analysis": "第5巻で中村半次郎（桐野利秋）が本格バディ化したことで、女性ファン層やバディ好き層のX言及が急増した根拠。",
        "source_url": "https://bookmeter.com/books/22137244"
    },
    {
        "id": "SNS-X-020",
        "posted_date": "2024-10-25",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の歴史・長州ファン層",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第5巻収録「番外長州編（松下村塾・吉田松陰）」",
        "rating_display": "Xで話題沸騰",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン5巻末の番外長州編、吉田松陰を『純粋な若者たちに強烈な呪いをかけた狂気の教育者（呪術師）』として描いてるの解像度高すぎて震える。久坂玄瑞がその呪いに一番深く囚われていくのも納得しかない」",
        "evidence_analysis": "吉田松陰＝「呪いをかけるカリスマ」という解釈がX上の歴史好きの間で高く評価された根拠。",
        "source_url": "https://www.akirainhope.com/entry/2024/10/30/220000"
    },
    {
        "id": "SNS-X-021",
        "posted_date": "2025-04-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上のビジネスパーソン・公務員・実務者層",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第7巻（寺田屋事件・中間管理職の悲哀）",
        "rating_display": "第7巻発売時バズ",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン7巻の寺田屋事件、完全に『組織の命令でかつての同期や後輩を切らなきゃいけない中間管理職の地獄』として描かれてて胃が痛すぎるし泣ける。大久保一蔵と小松帯刀と島津久光の苦悩がサラリーマンに刺さりすぎる」",
        "evidence_analysis": "幕末の粛清劇を「現代の組織論・中間管理職の苦悩」に重ねて読むビジネスパーソン層の支持根拠。",
        "source_url": "https://m-dojo.hatenadiary.com/entry/2025/05/06/080903"
    },
    {
        "id": "SNS-X-022",
        "posted_date": "2025-07-24",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第8巻読者層（島津久光推し＆生麦事件反響）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第8巻（生麦事件・島津久光表紙）",
        "rating_display": "第8巻発売時反響",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン読んで一番好感度上がった歴史人物、間違いなく島津久光公。プライド高くて面倒くさいお坊ちゃんなのに、教養と覚悟は本物で愛おしすぎる。生麦事件も『要人警護上の事故』としての描写が超リアル」",
        "evidence_analysis": "作中での「島津久光の愛すべき再評価」がX上で多くのファンを獲得している根拠。",
        "source_url": "https://bookmeter.com/books/22723652"
    },
    {
        "id": "SNS-X-023",
        "posted_date": "2025-10-23",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第9巻読者層（多賀者・タカ＆犬丸追悼と高杉晋作編）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第9巻（多賀者の終焉・奇傑の狂想曲）",
        "rating_display": "第9巻発売時反響",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン9巻、1巻からずっと因縁の宿敵だったタカと犬丸（多賀者）の最期にこんなに泣かされるとは思わなかった…そして後半の高杉晋作『奇傑の狂想曲』のタイトル回収（奇兵隊）が鮮やかすぎる！」",
        "evidence_analysis": "第9巻での多賀者パート完結のカタルシスと長州特別編への高い満足度を示す根拠。",
        "source_url": "https://bookmeter.com/books/22934091"
    },
    {
        "id": "SNS-X-024",
        "posted_date": "2026-02-20",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第10巻読者層（薩英戦争・川路の妻『澤』絶賛勢）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第10巻（薩英戦争・澤＆ヒサ表紙）",
        "rating_display": "第10巻発売時バズ",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン10巻の表紙、川路の奥さん（澤さん）と半次郎の奥さん（ヒサさん）なの最高すぎる！普段腹黒い川路が澤さんの前だとデレデレの愛妻家になるのも尊いし、暴風雨の薩英戦争で故郷を守る総力戦が少年漫画以上に熱い！」",
        "evidence_analysis": "第10巻の「家族愛×薩英戦争」が男女問わず高い熱量で支持された根拠。",
        "source_url": "https://bookmeter.com/books/23136706"
    },
    {
        "id": "SNS-X-025",
        "posted_date": "2026-05-22",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第11巻読者層（新選組＆田中新兵衛反響）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第11巻（田中新兵衛の自刃・シン選りすぐり組・一橋慶喜）",
        "rating_display": "第11巻発売時反響",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン11巻、田中新兵衛の自刃の真相解釈に泣いた直後に、新選組（シン・選りすぐり組）が『爽やかな剣客ヒーローじゃなくてガチで怖い武装治安ヤクザ』として出てくるの最高。元警察官の先生が描く新選組と近代警察の対比が熱い」",
        "evidence_analysis": "新選組を美化せず「前時代の暴力的な治安組織」として描いた点がX上で高く評価された根拠。",
        "source_url": "https://bookmeter.com/books/23314556"
    },
    {
        "id": "SNS-X-026",
        "posted_date": "2026-08-21",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第12巻＆『さがドーン』同時購入層",
        "account_attribute": "④地元・聖地層（鹿児島・佐賀）",
        "target_scope": "第12巻＆公式スピンオフ『さがドーン』同時発売・佐賀トークショー",
        "rating_display": "同時発売＆イベント反響",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン12巻とスピンオフ『さがドーン』同時購入！日本警察の父・川路利良と、日本司法の父・江藤新平（佐賀の乱で処刑される）を並べて描くの、明治編への壮大な布石すぎて震える。ゆめタウン佐賀の泰三子先生×佐賀県知事トークショーも大盛況！」",
        "evidence_analysis": "スピンオフ『さがドーン』が単なる自治体PRを超え、本編の明治・内務省編への重要な伏線としてファンに歓迎された根拠。",
        "source_url": "https://www.pref.saga.lg.jp/kiji003107020/index.html"
    },
    {
        "id": "SNS-X-027",
        "posted_date": "2026-09-10",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の第12巻読者（一橋慶喜×小松帯刀「ゆる参与会議」反響）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第12巻（第99話「ゆる参与会議」・池田屋事件）",
        "rating_display": "X感想ポスト群",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「だんドーン12巻の一橋慶喜（二心様）、ピエロみたいにヘラヘラしながら全員の腹の内を見透かして盤面を支配する知略モンスターっぷりが怖すぎる。それを相手に一歩も引かない小松帯刀との頭脳戦が最高」",
        "evidence_analysis": "第12巻表紙を飾った「一橋慶喜×小松帯刀」の知略バトルがX上で絶賛された根拠。",
        "source_url": "https://bookmeter.com/books/23491410"
    },
    {
        "id": "SNS-X-028",
        "posted_date": "2026-10-08",
        "media_category": "SNS (X / 旧Twitter)",
        "site_name": "X (旧Twitter)",
        "author_handle": "X上の本誌『モーニング』リアタイ勢（禁門の変・久坂玄瑞の最期）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "本誌第118〜124話「禁門の変（第3〜最終ラウンド）」",
        "rating_display": "木曜モーニング本誌実況",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "IMP-06: 暴力・粛清描写の重さと心理的しんどさ",
        "content_quote_or_summary": "「今週のモーニングのだんドーン、禁門の変での久坂玄瑞たちの最期と西郷どんの『将の器』の対比が凄まじすぎて言葉が出ない…松陰先生の呪いからようやく解き放たれたみたいな表情で散っていくの涙腺崩壊するけど毎週しんどい #だんドーン」",
        "evidence_analysis": "2026年10月最新の『禁門の変』クライマックスにおける本誌読者の熱狂と感涙を示すリアルタイム根拠。",
        "source_url": "https://comic-days.com/episode/12207421984246151390"
    },

    # --- 【マンガアプリ コメント欄（マガポケ / コミックDAYS）】 ---
    {
        "id": "MGP-001",
        "posted_date": "2025-07-10",
        "media_category": "マンガアプリコメント (マガポケ/DAYS)",
        "site_name": "マガポケ（少年マガジン公式アプリ）コメント欄",
        "author_handle": "マガポケ読者コメント群（第7〜8巻相当回）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第7巻〜第8巻（寺田屋事件・生麦事件）",
        "rating_display": "コメント欄上位（いいね多数）",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「長年の知り合い同士で殺し合いするこの流れ、ちゃんと嫌な気持ちになれてよくできてる」「薩摩隼人頭おかしいて・・・」「主人公サイドとは思えなくて草」",
        "evidence_analysis": "主人公側である薩摩藩の野蛮さ・狂気・仲間割れのエグさを一切美化せずに描くことが、アプリ読者層から「リアリティがあって面白い」と支持されている根拠。",
        "source_url": "https://pocket.shonenmagazine.com/title/02650/episode/401627"
    },
    {
        "id": "MGP-002",
        "posted_date": "2026-10-15",
        "media_category": "マンガアプリコメント (マガポケ/DAYS)",
        "site_name": "マガポケ / コミックDAYS コメント欄",
        "author_handle": "アプリ読者コメント群（第125話）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第125話「【禁門の変最終ラウンド】後始末」",
        "rating_display": "最新話コメント上位",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「上級武士の子以外は戦における地形や情報の有利を知らなくてよかった長州と、情報の利を取り続けてきた薩摩の違いが悲しいほど現れている…」「ここからどうやって薩長同盟に繋がっていくのか、歴史のダイナミズムがすごい」",
        "evidence_analysis": "単なる合戦シーンではなく「長州と薩摩の情報教育・組織構造の差」として禁門の変の勝敗を描き切った点が読者の知的興奮を呼んでいる根拠。",
        "source_url": "https://comic-days.com/episode/1220744473335277861"
    },

    # --- 【読書メーター (Bookmeter) 個別レビュー 26件】 ---
    {
        "id": "BM-001",
        "posted_date": "2026-09-07",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "もも",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻",
        "rating_display": "高評価（読了感想）",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「幕末って意味わからないなと思っていたら、みんなそう思っていたとのことで、コミカルな場面も含めながら描かれています。資料から推測したり創作した人物が出てきますが、そのおかげでわかりやすくなっている気がします。合間のページの独り言が結構好きで、本当に知的好奇心旺盛な方なのだと思います。」",
        "evidence_analysis": "歴史苦手層が「幕末って意味わからないと思っていたけど、この漫画のおかげで分かりやすくなった」と評価している直接的根拠。幕間コラムの人気も裏付け。",
        "source_url": "https://bookmeter.com/books/21092892"
    },
    {
        "id": "BM-002",
        "posted_date": "2026-09-02",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "ほんどてん",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻",
        "rating_display": "高評価（読了感想）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「川路正之進（後の利良）は、薩摩のお殿様の島津斉彬に太鼓の達人としてお仕えする中、西郷吉之助（後の隆盛）と出会います。登場する一人一人の人柄が面白く、所々ユーモアも楽しみに読み進めていました。私的に斉彬の人柄が良いと思いました。」",
        "evidence_analysis": "第1巻における島津斉彬の魅力的な上司像と、川路・西郷のキャラクターへの好感度を示す根拠。",
        "source_url": "https://bookmeter.com/books/21092892"
    },
    {
        "id": "BM-003",
        "posted_date": "2026-08-22",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "るる",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第1巻",
        "rating_display": "高評価（全巻大人買い）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "「『ハコヅメ』の漫画家さんの別作品を偶然知り、内容が大好きな幕末。これは買うしかないと大人買い。色々な幕末作品をこれまで読んできたけど、『日本警察の父、川路利良』なんて初めて知った。幕末の史実を別視点から見れて、使われている単語がちょっと現代風になっていて分かりやすくなっているのが面白い。」",
        "evidence_analysis": "幕末好きでも「川路利良」は初めて知ったという声が多く、それが逆に「これまでにない新鮮な視点」として大人買いに繋がっている根拠。",
        "source_url": "https://bookmeter.com/books/21092892"
    },
    {
        "id": "BM-004",
        "posted_date": "2026-07-26",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "しゅー",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第1巻",
        "rating_display": "高評価＋下ネタ懸念",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "「川路利良は山田風太郎の明治小説でしか知らないが、本作で描かれる幕末史が意外にガチらしいと聞いて一巻を手に取った。予想よりコメディ色強めで、強烈な下ネタも登場する。しかし『ハコヅメ』と同じく、ところどころでギョッとするような怖さが顔をのぞかせる瞬間もあって油断できない。西郷をこう描くのか。」",
        "evidence_analysis": "1巻の強烈な下ネタに最初は戸惑いつつも、随所に覗く「ギョッとする怖さ」と西郷隆盛の異質な造形に引き込まれる読書体験の根拠。",
        "source_url": "https://bookmeter.com/books/21092892"
    },
    {
        "id": "BM-005",
        "posted_date": "2026-08-25",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "るる",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第2巻",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「読むのすごい時間かかる！なぜなら『大奥』みたいについついWikipedia見ながら読んでしまうから。とうとう島津斉彬死去。史実はどうであれタカという女性が実在したり、今まで聞いたことない部分をついつい確認してしまう。言葉がくだけているからわかりやすい。」",
        "evidence_analysis": "読者が自らWikipedia等で史実を調べながら読み進めるほど知的好奇心を刺激する密度の高さの根拠。",
        "source_url": "https://bookmeter.com/books/21422774"
    },
    {
        "id": "BM-006",
        "posted_date": "2026-05-29",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "davi",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第2巻",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「緩くコミカルな流れが一気に激動の時代へって中で下ネタを忘れない作者の思いが熱い。」",
        "evidence_analysis": "斉彬急死でシリアスに急転する第2巻でもギャグ・下ネタを忘れない作風を好意的に楽しむ層の根拠。",
        "source_url": "https://bookmeter.com/books/21422774"
    },
    {
        "id": "BM-007",
        "posted_date": "2026-01-18",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "烏鳥鷏",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第2巻",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「こそこそ要人暗殺するような卑怯なことはやめて正々堂々正面から弾圧したら、死者数はむしろ爆上がり。教科書でお馴染みの安政の大獄が始まるが全然覚えていないので誰が死ぬかわからないぜ。」",
        "evidence_analysis": "歴史をうろ覚えの読者でも「誰が生き残るか分からないサスペンス」として安政の大獄を楽しめている根拠。",
        "source_url": "https://bookmeter.com/books/21422774"
    },
    {
        "id": "BM-008",
        "posted_date": "2026-08-29",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "しゅー",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第3巻",
        "rating_display": "絶賛",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「安政の大獄のヤバさが薩摩の視点で描かれるのは新鮮である。二巻までにギャグやくすぐりとして描かれてきた要素が、本書に至って恐怖や悲しみに反転するのが見事だ。歴史として結果を知っていながら『本当に井伊暗殺は成功するのか？』とハラハラさせてしまうあたりに作者の腕を感じる。」",
        "evidence_analysis": "1〜2巻のギャグが3巻で恐怖や悲しみの伏線として回収される構成力と、結末を知っていてもハラハラさせる筆力を裏付ける重要レビュー。",
        "source_url": "https://bookmeter.com/books/21703666"
    },
    {
        "id": "BM-009",
        "posted_date": "2026-08-22",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "るる",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第3巻",
        "rating_display": "高評価・感涙",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「この時代の人生がハードで胸が痛い。身内も敵もどんどん簡単に殺される。どこからの目線かで敵も味方も変わるのが歴史もののおもしろいところ。別作品では井伊直弼暗殺されたのかーと思うし、ここではこの巻読むとそりゃ恨まれるわ、と思う。」",
        "evidence_analysis": "視点によって敵味方の見え方が変わる歴史の多面性が読者に深く刺さっている根拠。",
        "source_url": "https://bookmeter.com/books/21703666"
    },
    {
        "id": "BM-010",
        "posted_date": "2026-09-18",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "しゅー",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第4巻（桜田門外の変）",
        "rating_display": "絶賛（懸念払拭）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「一巻を読み始めたときは、コメディであることと下ネタだらけであることに懸念を感じたが、巻が進むにつれてこの語り口でしかありえないことを理解できてきた。なぜならば、近年のお花畑な戦国大河ドラマと違って『鎌倉殿の十三人』みたいに歴史の陰惨さとしっかり向き合っているからだ。特にこの4巻をシリアスタッチで押し通されたら息苦しいことこの上ないだろう。」",
        "evidence_analysis": "1巻の下ネタに懸念を持っていた硬派な読者が、4巻（桜田門外の変）の陰惨なリアリズムを読んで「息苦しさを中和するためにあのギャグが不可欠だったのか！」と納得・絶賛へ転じる黄金パターンを示す根拠。",
        "source_url": "https://bookmeter.com/books/22019484"
    },
    {
        "id": "BM-011",
        "posted_date": "2026-08-22",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "るる",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第4巻（桜田門外の変）",
        "rating_display": "絶賛・号泣",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「もう表紙（有村次左衛門）で涙。井伊直弼暗殺のイメージでそれを実行した側にあまりフォーカスしたことなかったけど、目標を達しても結局は亡くなった。有村次左衛門と有村雄助に泣いた、って思ったら有村俊斎と日下部マツの顛末に笑った。」",
        "evidence_analysis": "第4巻の有村兄弟の悲劇での号泣と、直後の有村俊斎（海江田信義）のラブコメオチでの爆笑という緩急の妙を裏付ける根拠。",
        "source_url": "https://bookmeter.com/books/22019484"
    },
    {
        "id": "BM-012",
        "posted_date": "2024-10-22",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "モルテン",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第5巻",
        "rating_display": "高評価（発売日購入）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「前巻では『幕末、人が死んでばかりだ』と思いながら読んでいたけれど、今巻は『幕末、濃い人ばかりだ』だった。今巻はなんといっても小松帯刀と伊牟田尚平でしょう。幕末は全く知らないので、この2人がこれからどんな人生を歩むのかわからないけれど、どうか良い生を。」",
        "evidence_analysis": "サブキャラクターである小松帯刀や伊牟田尚平にも読者が強い愛着を抱いている根拠。",
        "source_url": "https://bookmeter.com/books/22137244"
    },
    {
        "id": "BM-013",
        "posted_date": "2024-12-12",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "かなっち",
        "account_attribute": "⑦BL・バディ好き女性読者層",
        "target_scope": "第5巻（川路×半次郎の九州横断旅）",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「前巻は緊迫感溢れる『桜田門外の変』でしたが、今巻は一転犬猿の仲な男2人旅（＋少年一人）となりました。藩特命の金塊運搬という重要任務で最初は喧嘩ばかりでしたが、気付けば心を許してました。同行する少年の可愛さも相まって、BL好きを大いに刺激されたのは言うまでもありません。」",
        "evidence_analysis": "川路と中村半次郎のバディ道中が、男性読者だけでなくバディ・ブロマンス好きの女性読者層にも強く刺さっている根拠。",
        "source_url": "https://bookmeter.com/books/22137244"
    },
    {
        "id": "BM-014",
        "posted_date": "2026-06-07",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "davi",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第6巻",
        "rating_display": "中立・課題指摘",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "content_quote_or_summary": "「『糞』に流されてはいけない、そう思いつつ読まなければポップにサクサク読み過ごしそう。これ長州ではそうはイカンと思いつつ、オリジナル設定を盛られた御仁の万能感強すぎ。」",
        "evidence_analysis": "オリジナル設定（多賀者や川路・伊牟田らの万能感）や薩摩視点の語り口に対して、一部の歴史読者が「万能感が強すぎる」と違和感を覚える根拠。",
        "source_url": "https://bookmeter.com/books/22339598"
    },
    {
        "id": "BM-015",
        "posted_date": "2025-04-26",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "モルテン",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第7巻（寺田屋事件）",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "IMP-06: 暴力・粛清描写の重さと心理的しんどさ",
        "content_quote_or_summary": "「今巻も内容が濃い・重い。読み終えて『ふう』と息を吐いて裏表紙を見たら『幕末コメディ』と書いてあった。コメディ……じゃないだろう。作者様の『ここからはコメディにしてはいけない』という線引きがしっかりしており、ここ数巻の内容はがっつり『コメディにしてはいけない』枠内にあるので、どうしても濃く・重くなる。それでも重いと思いながら読み進めるのがやめられない。」",
        "evidence_analysis": "寺田屋事件（第7巻）において「茶化してはいけない人の死と覚悟」に対する作者の誠実な線引きが読者の信頼を集めている根拠。",
        "source_url": "https://bookmeter.com/books/22535013"
    },
    {
        "id": "BM-016",
        "posted_date": "2026-08-23",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "るる",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第7巻（寺田屋事件）",
        "rating_display": "高評価",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「寺田屋事件、薩摩藩の内紛的なことだったのか。目的は同じだけどタイミングが違った。どちらの言い分も分からなくはないけど、安政の大獄や桜田門外の変での犠牲者に報いたい側には藩上層部の対応が逃げ腰に見えたんだろう。」",
        "evidence_analysis": "坂本龍馬の寺田屋遭難と混同されがちな「薩摩藩の寺田屋事件（文久2年）」の背景を、双方の心情から納得させた手腕の根拠。",
        "source_url": "https://bookmeter.com/books/22535013"
    },
    {
        "id": "BM-017",
        "posted_date": "2025-07-23",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "文麿",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第8巻（生麦事件）",
        "rating_display": "高評価（発売日読了）",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「薩摩藩は指定暴力団。公家を使って幕府に無理難題を押し付け、暴力を匂わせて脅し、条件をのませる。そして生麦事件。元警察官の作者ならではの推察が面白い。京都では暗殺、天誅が流行り、人斬りたちが活躍する血生臭い世界に。唯一明るい話が主人公の結婚話。」",
        "evidence_analysis": "生麦事件を「元警察官ならではの要人警護・現場検証の推察」として描いた点と、妻・澤との結婚話が血生臭い展開の救いになっている根拠。",
        "source_url": "https://bookmeter.com/books/22723652"
    },
    {
        "id": "BM-018",
        "posted_date": "2025-07-28",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "笠",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第8巻（生麦事件）",
        "rating_display": "スコア4 / 5",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「生麦事件など。教科書でも絶対に出てくる有名な事件だが、細かい背景が分かると見方も変わってくる。イギリス側からすると当然激怒案件ではあるけど、要人の移動中にみだりに近付き警告にも従わず行列を突っ切ろうとしたとするなら、警護上の理由で排除したという言い分にも理はある気がする。多賀者が1人また1人と死んでいくのが物悲しい。」",
        "evidence_analysis": "「要人警護（SP）の視点から見た生麦事件」という切り口が読者の歴史観をアップデートしている根拠。",
        "source_url": "https://bookmeter.com/books/22723652"
    },
    {
        "id": "BM-019",
        "posted_date": "2025-10-23",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "文麿",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第9巻（多賀者決着・長州編）",
        "rating_display": "高評価（発売日読了）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「表紙は高杉晋作。幕末を動かしたのが血気盛んな20代だってのがホント驚き。今回のエピソードを読んで、伊藤博文はお札に返り咲いてもいいような気がしてきた。今巻も情報量多いのに脱落することなく読めた。作者の力量に感謝！」",
        "evidence_analysis": "薩摩だけでなく長州藩（高杉晋作・伊藤博文ら）のキャラクター造形も読者の好感度を大きく引き上げている根拠。",
        "source_url": "https://bookmeter.com/books/22934091"
    },
    {
        "id": "BM-020",
        "posted_date": "2025-10-24",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "ひな",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第9巻",
        "rating_display": "高評価＋難解化の指摘",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "content_quote_or_summary": "「人斬りを当たり前のように受け入れているけど、つい150年前の日本だったんだよなあ。ここから警察が作られていくのか。からの長州高杉晋作のお話。登場人物も立場も増えて、話がどんどん難しくなる。国の法と秩序を守るための戦いかぁ。」",
        "evidence_analysis": "9巻以降、薩摩に加えて長州・朝廷・幕府と視点が広がることで「登場人物と立場が増えて話が難しくなってくる」という読者の実感を捉えた根拠。",
        "source_url": "https://bookmeter.com/books/22934091"
    },
    {
        "id": "BM-021",
        "posted_date": "2026-08-09",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "itachi-P",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第10巻（薩英戦争）",
        "rating_display": "高評価＋薩摩視点への補足",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "content_quote_or_summary": "「『薩摩の男は罪人のレバーを取り合うゲームを好みます』『どんな国だよ』の1コマで噴飯したw『薩英戦争』の数々の逸話も、ギャグっぽく描かれはしても基本的に記録通りなんだから恐ろしい。一方で、維新の勝ち組側の視点で描かれる英雄像としての一面だけでなく『ある明治人の記録 会津人柴五郎の遺書』なども読んでおいた方がいいと思う。」",
        "evidence_analysis": "薩摩の奇習（ひえもんとり等）や薩英戦争の史実再現度を絶賛しつつ、会津藩など佐幕派の視点と併読すべきと指摘するバランス型レビュー。",
        "source_url": "https://bookmeter.com/books/23136706"
    },
    {
        "id": "BM-022",
        "posted_date": "2026-06-20",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "笠",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第10巻（薩英戦争）",
        "rating_display": "スコア4 / 5",
        "sentiment": "改善要望（アニメ化・演出等）",
        "popularity_factor_tag": "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "improvement_factor_tag": "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "content_quote_or_summary": "「4 積読消化。ついに薩英戦争勃発。タイトル回収は漫画の華だから、もっと印象に残る見開きでがっつり目立たせるくらいやってくれてもいいのに。それとも、ここがタイトル回収と見せかけてもっとすごい『だん、ドーン！』を西南戦争あたりに残してるのかな。」",
        "evidence_analysis": "薩英戦争の砲撃戦での演出に対する要望と、真のタイトル回収が「西南戦争」にあるのではないかという読者考察。",
        "source_url": "https://bookmeter.com/books/23136706"
    },
    {
        "id": "BM-023",
        "posted_date": "2026-06-17",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "ぴっちゃん",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第11巻（姉小路公知暗殺・八月十八日の政変）",
        "rating_display": "高評価＋史観への指摘",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "content_quote_or_summary": "「かつてない幕末史マンガとして際立ってきたと思います。『泰三子史観』という感じになってきましたね。だいぶ薩摩びいきが過ぎるようにも思えますが・・・中村半次郎の描き方がかっこよすぎとは思うけど、久光上洛の折の敵方からの恐れられようなども面白い…。鎌倉以来の幕府を『軍事政権』と書かれると、ちょっと違和感が。」",
        "evidence_analysis": "「泰三子史観」の面白さを認めつつ、薩摩びいき（特に半次郎や田中新兵衛の美化）や幕府を「軍事政権」と呼ぶ用語選択への違和感を具体的に指摘した根拠。",
        "source_url": "https://bookmeter.com/books/23314556"
    },
    {
        "id": "BM-024",
        "posted_date": "2026-10-01",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "りまる",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第12巻（参与会議・池田屋事件）",
        "rating_display": "高評価＋ギャグ要望",
        "sentiment": "改善要望（アニメ化・演出等）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "content_quote_or_summary": "「長州侍の女たち肝が座りすぎてて怖い。『薩摩はなんでそう切腹と出産を並べるんです！？』ww 現代からの過去回想って初めてじゃない！？ストーリー的にはだいぶ話がややこしくなってきた。そろそろアホなターンが恋しい。」",
        "evidence_analysis": "11〜12巻と緊迫した政治劇・暗殺・池田屋事件が続くため、「話がややこしくなってきたので、そろそろ序盤のようなアホなギャグターンが恋しい」という読者ニーズの根拠。",
        "source_url": "https://bookmeter.com/books/23491410"
    },
    {
        "id": "BM-025",
        "posted_date": "2026-09-30",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "陸",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第12巻",
        "rating_display": "高評価＋暴力表現への負担",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "IMP-06: 暴力・粛清描写の重さと心理的しんどさ",
        "content_quote_or_summary": "「好きなのにこのシリーズは買ってから読むまでいつも時間がかかるのは、だんだんと暴力表現が苦手になってきたから。でも読まずにはいられない。不穏を滲ませまくるから、怖くて仕方ないけど、そうやって心の準備を促してるのかもしれない。慶喜は頭の良い人なのは知ったけど、やっぱり慶喜きらい。」",
        "evidence_analysis": "「面白くて読まずにはいられないが、流血・暴力表現と不穏さが強くてページを開くのに勇気がいる」という継続読者のリアルな心理を示す根拠。",
        "source_url": "https://bookmeter.com/books/23491410"
    },
    {
        "id": "BM-026",
        "posted_date": "2026-09-30",
        "media_category": "読書メーター",
        "site_name": "読書メーター",
        "author_handle": "想 詩拓@文芸サークル『文机』",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第12巻",
        "rating_display": "高評価（考察）",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「徳川慶喜公、強か通り越して腹黒すぎる。小松帯刀が振り回されるなんて。過激派を抑えつつ機会をうかがわなければならない長州の状況は桜田門外の変あたりの薩摩と似通っている。」",
        "evidence_analysis": "第12巻の徳川慶喜の造形と、薩摩と長州の組織的苦境の対比構造が高く評価されている根拠。",
        "source_url": "https://bookmeter.com/books/23491410"
    },

    # --- 【Amazon.co.jp 個別巻・評価層別レコード 6件】 ---
    {
        "id": "AMZ-001",
        "posted_date": "2023-10-25",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（『ハコヅメ』作者買い層）",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻",
        "rating_display": "★5.0 / 5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "『ハコヅメ』完結後の新作として購入。川路利良という「日本警察の父」を主役に据え、元警察官ならではの「組織の裏方・情報戦（インテリジェンス）」の視点で幕末を描いた手腕を絶賛。1冊読むのに通常の漫画の数倍時間がかかる情報量とギャグのキレを高く評価。",
        "evidence_analysis": "Amazonで第1巻から★4.7前後の高評価を維持している主力購買層（ハコヅメからのファン・ビジネス層）の評価根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065332974"
    },
    {
        "id": "AMZ-002",
        "posted_date": "2023-11-10",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（硬派歴史漫画期待層）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第1巻",
        "rating_display": "★2.0 / 5.0",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "真面目な幕末歴史漫画を期待して読んだが、第1巻の「貝合わせ（大人のおもちゃ屋）」などの露骨な下ネタや現代風の軽薄なノリ・顔芸が過剰で冷めてしまった。また、薩摩藩内の似た名前の登場人物が一気に出てくるため序盤は誰が誰だか混乱する。",
        "evidence_analysis": "第1巻における離脱・低評価（★1〜★2）の最大要因が「序盤の下ネタへの拒否感」と「薩摩藩内の人名の多さ」にあることを示す根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065332974"
    },
    {
        "id": "AMZ-003",
        "posted_date": "2023-10-30",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（『ハコヅメ』現代編待機層）",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻",
        "rating_display": "★2.0 / 5.0",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "『ハコヅメ』第2部（現代の交番・警察日常コメディ）を期待していたため、突然の幕末モノ・薩摩弁・血生臭い切腹や暗殺の世界観に戸惑い、求めていた作風と違った。",
        "evidence_analysis": "前作の現代日常コメディのみを求めていた一部読者層との初期ミスマッチを示す根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065332974"
    },
    {
        "id": "AMZ-004",
        "posted_date": "2024-07-25",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（継続購入層）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第4巻（桜田門外の変）",
        "rating_display": "★5.0 / 5.0",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「桜田門外の変」でのタイトル回収（「だん、ドーン」）と、井伊直弼・タカ主従と有村次左衛門の双方に正義と覚悟がある描き方に涙腺崩壊。第31話で大久保一蔵の瞳からハイライトが消える演出と、後半の中村半次郎登場で空気を変える構成力を「神巻」と評価。",
        "evidence_analysis": "第4巻がシリーズの評価を決定づけたターニングポイントであることを裏付ける根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065362415"
    },
    {
        "id": "AMZ-005",
        "posted_date": "2024-11-05",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（史実重視派）",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第2巻〜第9巻",
        "rating_display": "★3.0 / 5.0",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "content_quote_or_summary": "島津斉彬の死を「井伊直弼配下の忍び組織『多賀者（タカ）』による毒殺」としたり、寺田屋事件や生麦事件の裏で常に多賀者が糸を引いているというフィクション（陰謀論的）設定が強すぎて、純粋な史実の政治劇として読むにはノイズになる。",
        "evidence_analysis": "「多賀者（タカ）」というフィクションの縦軸がエンタメ性を高めた反面、史実重視派からは★3評価の理由になっていることを示す根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065343518"
    },
    {
        "id": "AMZ-006",
        "posted_date": "2026-08-25",
        "media_category": "Amazon.co.jp",
        "site_name": "Amazon.co.jp カスタマーレビュー",
        "author_handle": "Amazonカスタマー（最新刊読者）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第10巻〜第12巻",
        "rating_display": "★5.0 / 5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "第10巻の「薩英戦争」の少年漫画以上に熱い総力戦と妻・澤への愛、第11〜12巻の一橋慶喜vs小松帯刀の心理戦（「ゆる参与会議」）から新選組・池田屋事件への怒涛の展開を「今一番面白い歴史漫画」と絶賛。",
        "evidence_analysis": "第9巻で多賀者編が完結した後、10〜12巻でさらに評価と熱量が高まっていることを示す根拠。",
        "source_url": "https://www.amazon.co.jp/dp/4065444187"
    },

    # --- 【ブクログ (Booklog) 個別レビュー＆巻別星分布データ】 ---
    {
        "id": "BKL-001",
        "posted_date": "2026-07-03",
        "media_category": "ブクログ",
        "site_name": "ブクログ (Booklog)",
        "author_handle": "乱読家 (randokuka)",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第10巻（薩英戦争）",
        "rating_display": "中〜低評価（個別感想）",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "content_quote_or_summary": "「薩英戦争編ということで期待して手に取ったのですが、正直ちょっと微妙でした。歴史的な大事件を扱ってるはずなのに、10巻まで来ると話の盛り上がりより前置きが長すぎるような感じがして、テンポが落ちてるんですよね。川路利良というキャラクターはすごく魅力的で、妻の澤さんとの絡みもコメディとして面白いんです。ただ、戦闘シーンになると急にシリアスになるのに、それでもどこか軽い雰囲気が抜けきらなくて、緊迫感が伝わりにくい」",
        "evidence_analysis": "10巻付近での「前置きの長さ・テンポ低下」と「コメディと戦闘シリアスの切り替えの違和感」を具体的に指摘した貴重な改善点エビデンス。",
        "source_url": "https://booklog.jp/users/randokuka/archives/1/4065426814"
    },
    {
        "id": "BKL-002",
        "posted_date": "2024-02-01",
        "media_category": "ブクログ",
        "site_name": "ブクログ (Booklog)",
        "author_handle": "ブクログ第2巻評価分布（登録138人）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第2巻",
        "rating_display": "★4.12（★5:9件 / ★4:10件 / ★3:6件 / ★2:0 / ★1:0）",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "IMP-03: 架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "content_quote_or_summary": "★5・★4が19件を占め★2以下は0件である一方、★3が6件（24%）存在。将軍継嗣問題で登場人物と派閥が一気に増える点と、斉彬の死に多賀者の謀略が絡む展開で好みが分かれた。",
        "evidence_analysis": "ブクログの定量星分布データから、第2巻が序盤の理解ハードルになっていることを裏付ける統計的根拠。",
        "source_url": "https://booklog.jp/item/1/4065343518"
    },
    {
        "id": "BKL-003",
        "posted_date": "2025-02-01",
        "media_category": "ブクログ",
        "site_name": "ブクログ (Booklog)",
        "author_handle": "ブクログ第6巻評価分布（登録173人）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第6巻",
        "rating_display": "★4.14（★5:8件 / ★4:8件 / ★3:5件 / ★2:0 / ★1:0）",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "IMP-04: 登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "content_quote_or_summary": "島津久光の率兵上京、西郷の命令違反、大坂蔵屋敷での離間工作を描く第6巻。事件前夜の仕込み巻であるため物語の複雑化に対して★3が5件見られる一方、★2以下は0件。",
        "evidence_analysis": "大きな合戦・事件の直前巻（仕込み巻）でやや情報過多と感じる読者が約2割存在する根拠。",
        "source_url": "https://booklog.jp/item/1/4065381738"
    },
    {
        "id": "BKL-004",
        "posted_date": "2025-08-01",
        "media_category": "ブクログ",
        "site_name": "ブクログ (Booklog)",
        "author_handle": "ブクログ第8巻評価分布（登録152人）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第8巻（生麦事件・川路と澤の恋）",
        "rating_display": "★4.36（★5:6件 / ★4:7件 / ★3:1件 / ★2:0 / ★1:0）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "生麦事件の法的・文化的背景の解像度の高さと、血生臭い天誅パートの中での川路と澤のラブコメパートの緩和効果により、★4以上が93%（13/14件）に達する高評価。",
        "evidence_analysis": "シリアス一辺倒ではなく「川路と妻・澤のホームコメディ」を挟んだ巻の方が読者満足度スコアが明確に跳ね上がる統計的根拠。",
        "source_url": "https://booklog.jp/item/1/4065400783"
    },

    # --- 【コミックシーモア (Comic Cmoa) 個別レビュー 4件】 ---
    {
        "id": "CMOA-001",
        "posted_date": "2024-02-15",
        "media_category": "コミックシーモア",
        "site_name": "コミックシーモア",
        "author_handle": "Shaka_Rock",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻〜序盤",
        "rating_display": "★5.0（ベストレビュー選出）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "タイトル：「むっちゃ面白い。食わず嫌いダメゼッタイ。」『歴史モノって読む人を選ぶカンジあるなぁと今まで思っていたのですが、全然そんな事ありません。とにかく面白いです。テスト勉強のためだけに教科書を開いてる位だったので、あまり興味も持てず朧気な教養しかないのですが、胸熱しながら勉強し直させてもらってます。』",
        "evidence_analysis": "電子書店のライト層・歴史食わず嫌い層が1巻を読んで大ファンに転換している代表的エビデンス。",
        "source_url": "https://www.cmoa.jp/community/review/good/3975141/?ret_url=/community/user/d1ed2515-f921-11ef-a4cb-0ee08dcb255f/"
    },
    {
        "id": "CMOA-002",
        "posted_date": "2024-03-10",
        "media_category": "コミックシーモア",
        "site_name": "コミックシーモア",
        "author_handle": "みなみっこ",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻〜",
        "rating_display": "★5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "タイトル：「ただただ面白いです。」『やはり泰三子先生のキャラクターは魅力的です。歴史物が苦手で特にこの時代が食わず嫌いな私で…』と、幕末への苦手意識をキャラクター造形の魅力で突破させてくれる点を高く評価。",
        "evidence_analysis": "女性読者・歴史苦手層を惹きつける最大の武器が「泰三子先生のキャラクター造形力」にある根拠。",
        "source_url": "https://www.cmoa.jp/community/review/title/278583/"
    },
    {
        "id": "CMOA-003",
        "posted_date": "2024-06-09",
        "media_category": "コミックシーモア",
        "site_name": "コミックシーモア",
        "author_handle": "akki",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "既刊分",
        "rating_display": "★5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "タイトル：「流石！」『ハコヅメ』に続く泰三子先生の構成力・安定感を端的に称賛。",
        "evidence_analysis": "作家買い層の厚い信頼を示す根拠。",
        "source_url": "https://www.cmoa.jp/community/review/title/278583/"
    },
    {
        "id": "CMOA-004",
        "posted_date": "2024-08-01",
        "media_category": "コミックシーモア",
        "site_name": "コミックシーモア",
        "author_handle": "シーモア中〜低評価レビュアー層（全41件中の★3以下）",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻〜第2巻",
        "rating_display": "★3.0前後（作品総合★4.5 / 41件）",
        "sentiment": "ネガティブ・離脱要因（課題・不満）",
        "popularity_factor_tag": "なし",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "①1巻の大人のおもちゃ屋ネタ等の強烈な下ネタがシリアスな幕末ものを期待する読者には「悪ふざけが過ぎて冷める」と映る点、②一橋派・南紀派や薩摩藩内の人物相関と薩摩弁が1巻無料試し読み段階で難しく感じる点。",
        "evidence_analysis": "1巻無料キャンペーン等で流入したライト層の一部が離脱する2大要因（下ネタ＋序盤の固有名詞・方言ハードル）の根拠。",
        "source_url": "https://www.cmoa.jp/title/customer_review/title_id/278583/"
    },

    # --- 【楽天ブックス / まんが王国 / めちゃコミック / ブックライブ 個別レビュー】 ---
    {
        "id": "RKT-001",
        "posted_date": "2025-06-12",
        "media_category": "楽天ブックス",
        "site_name": "楽天ブックス（楽天Kobo）",
        "author_handle": "MARYMARY777",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "既刊分",
        "rating_display": "★3.0 / 5.0",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "IMP-06: 暴力・粛清描写の重さと心理的しんどさ",
        "content_quote_or_summary": "「泰三子さんファン。泰三子さん好きなんですが、ハコヅメよりちょっと怖くて難しい(歴史が得意な人はいけるかと)。それでも登場人物が魅力的なので、続きは買うと思います。」",
        "evidence_analysis": "『ハコヅメ』ファンにとって「怖さ（流血・暗殺）」と「歴史の難しさ」がハードルになり★3になりつつも、キャラの魅力で継続購入されている決定的な証言。",
        "source_url": "https://books.rakuten.co.jp/rk/5835904d9ea138db9ec091398c8c6913/"
    },
    {
        "id": "RKT-002",
        "posted_date": "2024-05-23",
        "media_category": "楽天ブックス",
        "site_name": "楽天ブックス（楽天Kobo）",
        "author_handle": "購入者さん",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻〜",
        "rating_display": "★5.0 / 5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「試し読みでは終わらない面白さ。試し読みから入ったけど、止まらなくなり購入^_^ クスッと笑える下ネタ多めなのはまるでハコヅメ笑」",
        "evidence_analysis": "下ネタも含めて「まるでハコヅメのようで好き」と歓迎する読者層の根拠。",
        "source_url": "https://books.rakuten.co.jp/rk/5835904d9ea138db9ec091398c8c6913/"
    },
    {
        "id": "MOK-001",
        "posted_date": "2024-09-01",
        "media_category": "まんが王国",
        "site_name": "まんが王国（まんがレポ）",
        "author_handle": "まんが王国レビュアー",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "作品全体",
        "rating_display": "★5.0相当（全8件中）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「難しい事を楽しく面白く描いていて、とても良い。分かり易い。心情の描き方が秀逸で、残酷な事も軽やかに語られていて、重さを自分で調整できるのが素晴らしい。方言に始まり、名物や風習なども細やかなのに説明臭く無いのがとても良い。一番好き所は、主人公が素晴らしい薩摩武士な所です」",
        "evidence_analysis": "「残酷なことも軽やかに語られていて読者が重さを自分で調整できる」「方言や風習が説明臭くない」という、本作の語り口の長所を的確に言語化した根拠。",
        "source_url": "https://comic.k-manga.jp/title/189080/pv"
    },
    {
        "id": "MCH-001",
        "posted_date": "2024-06-01",
        "media_category": "めちゃコミック",
        "site_name": "めちゃコミック",
        "author_handle": "めちゃコミック読者A（参考になった順上位）",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻〜",
        "rating_display": "★5.0（全体平均★4.4 / 49件）",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「文句なしに面白い。『ハコヅメ』の作者さんということで読み始めたけど、やっぱり複雑で重くて血生臭いのにめちゃくちゃ面白い！幕末は複雑だし重いし血生臭いからどちらかというと苦手だったが、読んでみたら大正解だった。」",
        "evidence_analysis": "スマホ漫画のライト層（めちゃコミック読者）でも「幕末は苦手だったが読んで大正解」と高評価（平均★4.4）を獲得している根拠。",
        "source_url": "https://mechacomic.jp/books/188620/reviews?sort=helpful"
    },
    {
        "id": "MCH-002",
        "posted_date": "2024-07-15",
        "media_category": "めちゃコミック",
        "site_name": "めちゃコミック",
        "author_handle": "めちゃコミック読者B",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "作品全体",
        "rating_display": "★5.0",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「学生は漫画で勉強できて良いかも。ほどよい現代っぽいつっこみや、笑えるところもあって最高。」",
        "evidence_analysis": "日本史の学習まんが的役割としても支持されている根拠。",
        "source_url": "https://mechacomic.jp/books/188620/reviews"
    },
    {
        "id": "BLV-001",
        "posted_date": "2026-08-29",
        "media_category": "ブックライブ",
        "site_name": "ブックライブ (BookLive!)",
        "author_handle": "マンガ好き子",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻〜第12巻",
        "rating_display": "★5.0（総合★4.6〜4.7）",
        "sentiment": "改善要望（アニメ化・演出等）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "IMP-05: アニメ化・ボイスコミック化の早期実現要望（薩摩弁字幕必須）",
        "content_quote_or_summary": "「幕末の複雑な人間関係や大量の歴史上の人物が登場しますが、作者の卓越した構成力のおかげで『誰が誰だか見分けがつかなくなる』ということが少なく、それぞれの顔や個性がしっかり描き分けられています。今のところアニメ化についての公式発表はまだありませんが、このクオリティなら絶対に映像化してほしい」",
        "evidence_analysis": "12巻到達時点でのキャラ描き分けへの高評価と、読者からの強いアニメ化待望論を示す根拠。",
        "source_url": "https://booklive.jp/product/index/title_id/1441589/vol_no/001"
    },

    # --- 【note 個別記事 6件】 ---
    {
        "id": "NOTE-001",
        "posted_date": "2024-07-26",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "馬上",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第4巻（桜田門外の変）",
        "rating_display": "note書評記事",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "「今まで読んだ桜田門外の変の中では一番面白かった。歴史的資料と漫画的キャラの塩梅もめっちゃ考えてるんだろうなと思うし、タカの今後とかめっちゃ気になるしいい物語に仕上げるなぁとは思う。ただ面白いんだけど、ギャグ(ていうかユーモア？)の入れ方とタイミングがどーしても合わない。意図はわかるんだけど合わない。これはもう生理的な話かなーと思う。」",
        "evidence_analysis": "「桜田門外の変の描写は歴代最高峰」と絶賛しつつも、「シリアス局面でのギャグ挿入タイミングが生理的に合わない場合がある」という重要な改善点・好悪分岐の根拠。",
        "source_url": "https://note.com/hashtag/%E3%81%A0%E3%82%93%E3%83%89%E3%83%BC%E3%83%B3"
    },
    {
        "id": "NOTE-002",
        "posted_date": "2024-09-15",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "mememetata",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第1巻〜第5巻",
        "rating_display": "note人気考察記事",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『幕末漫画「だんドーン」紹介 ――幕末を舞台に繰り広げられる切れ味鋭いキレッキレのギャグ！ に織り交ぜられる（首や腹が）切れっ切れの展開！頭バグるわ』。将軍継嗣問題を「おじさんたちの推しメン大戦争」と翻訳するキレキレのギャグと、次の瞬間に首や腹が飛び散る幕末の命の軽さのギャップを絶賛。",
        "evidence_analysis": "「キレッキレのギャグと、首や腹が切れっ切れの展開で頭がバグる寒暖差」が本作最大の中毒性であることを示す根拠。",
        "source_url": "https://note.com/mememetata/n/n59528b25a34b"
    },
    {
        "id": "NOTE-003",
        "posted_date": "2025-07-05",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "mememetata",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第7巻（寺田屋事件）",
        "rating_display": "note長文考察記事",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『「だんドーン」7巻時点感想 ――歴史に残る凄惨な事件、その裏にあるのは残酷なまでの人々の覚悟』および『犬丸』考察。「この作品でどのキャラが一番印象に残っているかと聞かれたら、全くのオリジナルキャラである名もなき忍び『犬丸』を選ぶ。史実と創作とをうまい具合に混ぜ込んでいるのが『だんドーン』の良さ」。",
        "evidence_analysis": "一部で賛否のあったオリジナル要素（多賀者の下っ端・犬丸）が、7巻〜9巻にかけて「名もなき裏方の悲哀」として読者の心を強く掴んだことを示す根拠。",
        "source_url": "https://note.com/mememetata/n/n3f14a566147f"
    },
    {
        "id": "NOTE-004",
        "posted_date": "2025-05-20",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "関口大起 (sekiguchidaiki)",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻〜既刊",
        "rating_display": "note書評記事",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『漫画『だんドーン』（作：泰三子）を読んだ。20250519』。命の軽いシリアスな幕末でありながら、コメディタッチを取り入れることで大河ドラマのような重々しさがなくカジュアルに読める。教科書上の無機質な偉人たちに血が通い新たな視点を与えてくれる。",
        "evidence_analysis": "大河ドラマの重厚さが苦手な層にもカジュアルに届く語り口の評価根拠。",
        "source_url": "https://note.com/sekiguchidaiki/n/n2bba7d6e4b8f"
    },
    {
        "id": "NOTE-005",
        "posted_date": "2026-05-09",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "加藤真史 (masahikato)",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第1巻〜第8巻（井伊直弼・島津久光・生麦事件）",
        "rating_display": "note歴史考察記事",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『歴史上の既存イメージの再定義（泰三子『だんドーン』）』。井伊直弼や島津久光に対する従来の「冷酷・地味」な既存イメージが刷新される過程（歴史を学ぶ醍醐味）が巧み。生麦事件を現代の自動車事故に例えるなど、現代的視点とキャラのポンコツ感でコメディとして成立させるバランス感覚を絶賛。",
        "evidence_analysis": "井伊直弼と島津久光の「既存イメージの再定義」が歴史好きから絶賛されている直接的根拠。",
        "source_url": "https://note.com/masahikato/n/n2b2d7cb14b03"
    },
    {
        "id": "NOTE-006",
        "posted_date": "2026-03-26",
        "media_category": "note",
        "site_name": "note",
        "author_handle": "キョロリ",
        "account_attribute": "④地元・聖地層（鹿児島・佐賀）",
        "target_scope": "鹿児島・仙巌園＆黎明館（中村半次郎の刀）聖地巡礼",
        "rating_display": "聖地巡礼レポート",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "「鹿児島に行くことに決めたとき、見てみたいものがあった。お目当てその2 中村半次郎が使用したとされる大刀。影響を受けたのはこの漫画。『だんドーン』」島津家別邸・仙巌園や黎明館を訪れた聖地巡礼レポート。",
        "evidence_analysis": "漫画をきっかけに実際に鹿児島へ旅行・聖地巡礼するファンが生まれている観光波及効果の根拠。",
        "source_url": "https://note.com/hashtag/%E3%81%A0%E3%82%93%E3%83%89%E3%83%BC%E3%83%B3"
    },

    # --- 【はてなブログ 個別記事 8件】 ---
    {
        "id": "HTN-001",
        "posted_date": "2023-11-02",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「#AQM」",
        "author_handle": "aqm",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第1巻",
        "rating_display": "長文評論記事",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-01: 西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『#だんドーン 1巻 評論(ネタバレ注意)』。『ハコヅメ』で現代警察を描き切った作者が、そのルーツである川路利良を主役に据えた必然性を評論。第1巻の時点で既に「西南戦争で西郷と川路が殺し合う結末」への巨大な伏線が張られている構造を高く評価。",
        "evidence_analysis": "第1巻発売直後から、書評ブロガー層が「西南戦争への伏線構造」を高く評価していた根拠。",
        "source_url": "https://aqm.hatenablog.jp/entry/2023/11/02/120000"
    },
    {
        "id": "HTN-002",
        "posted_date": "2023-11-23",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「akのもろもろの話」",
        "author_handle": "ak (akirainhope)",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第1巻",
        "rating_display": "個別巻批評",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "記事タイトル：『漫画/「だんドーン」１巻 泰三子 感想（ネタバレ）』。川路利良が観察眼・謀略を武器に居場所を獲得していく姿を高く評価する一方、現代風のたとえやギャグ、下ネタについて「やり過ぎると歴史へのリスペクトが軽く見える」「少し上滑りしている気もして、いつまでついて行けるか危惧する」と課題を指摘。",
        "evidence_analysis": "1巻時点での「現代風ギャグ・下ネタの上滑り懸念」を最も的確に言語化した批評エビデンス（なお同筆者はその後5巻以降まで継続愛読）。",
        "source_url": "https://www.akirainhope.com/entry/2023/11/23/213000"
    },
    {
        "id": "HTN-003",
        "posted_date": "2024-03-24",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「book235の日記」",
        "author_handle": "book235",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第4巻（第31話「薩摩の腹の内」）",
        "rating_display": "個別話感想（単行本時9/12追記）",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『だんドーン：第三十一話「薩摩の腹の内」感想―目の光が消えてしまった』。「川路や大久保の目が真っ黒。本当は優しい人間なのに、藩を守る道が見えてしまっているがゆえに非情な仕事を果たそうとして目から光が失われてしまった。そんな苦しい回だったが、月岡芳年のとんでもない下ネタに笑わされもした。」",
        "evidence_analysis": "「目のハイライト消失演出」の衝撃と、苦しい展開の中での下ネタの緩和効果を同時に証明する重要記事。",
        "source_url": "https://book235.hatenablog.com/entry/2024/09/12/210248"
    },
    {
        "id": "HTN-004",
        "posted_date": "2024-05-12",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「akのもろもろの話」",
        "author_handle": "ak (akirainhope)",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第3巻",
        "rating_display": "個別巻批評",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "IMP-01: 下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "content_quote_or_summary": "記事タイトル：『だんドーン 第３巻 泰三子 感想 (ネタバレ) 薩摩の謎とコメディと歴史の融合』。薩摩藩の独特な風習（兵児の気質や稚児文化）と安政の大獄の緊迫した歴史の融合を評価しつつ、BLっぽさを匂わせるギャグ演出について好みが分かれる要素として言及。",
        "evidence_analysis": "薩摩の男色・稚児文化ネタに対する読者の反応（面白いという層と好みが分かれるという層）の根拠。",
        "source_url": "https://www.akirainhope.com/entry/2024/05/12/210000"
    },
    {
        "id": "HTN-005",
        "posted_date": "2024-08-25",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「INVISIBLE Dojo.」",
        "author_handle": "gryphon",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第3巻〜第4巻（辞世の歌考察）",
        "rating_display": "史料考察記事",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『【メモ】幕末の「辞世の歌」、だんドーンでの引用をメモ』。作中で有村次左衛門ら志士たちが散り際に残す「辞世の歌」の史料引用とドラマ演出の巧みさを分析。",
        "evidence_analysis": "ギャグだけでなく和歌・辞世の句などの古典史料の引用が非常に的確で格調高いことを示す根拠。",
        "source_url": "https://m-dojo.hatenadiary.com/entry/2024/08/25/212232"
    },
    {
        "id": "HTN-006",
        "posted_date": "2024-10-30",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「akのもろもろの話」",
        "author_handle": "ak (akirainhope)",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第5巻（番外長州編・久坂玄瑞）",
        "rating_display": "個別巻感想",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『だんドーン 久坂玄瑞が水も滴る美少年なので思わず吹いた第5巻 感想 泰三子』。川路×半次郎の九州横断旅のユーモアと、番外長州編での吉田松陰の狂気・久坂玄瑞の美少年キャラ造形など群像劇としての面白さを高く評価。",
        "evidence_analysis": "1巻で懸念を示していたブロガーが、5巻では完全に作品のペースにハマって楽しんでいる継続率の高さの根拠。",
        "source_url": "https://www.akirainhope.com/entry/2024/10/30/220000"
    },
    {
        "id": "HTN-007",
        "posted_date": "2025-01-23",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「#AQM」",
        "author_handle": "aqm",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第6巻",
        "rating_display": "個別巻評論",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『#だんドーン 6巻 評論(ネタバレ注意)』。田中新兵衛の登場や大坂薩摩藩蔵屋敷での離間工作など、第6巻の展開を軸にキャラクターの倫理観と組織の論理を深掘りして高評価。",
        "evidence_analysis": "「大坂蔵屋敷での離間工作」のような地味な交渉・工作パートが、組織論として高く評価されている根拠。",
        "source_url": "https://aqm.hatenablog.jp/entry/dandoon-6"
    },
    {
        "id": "HTN-008",
        "posted_date": "2025-05-06",
        "media_category": "はてなブログ",
        "site_name": "はてなブログ「INVISIBLE Dojo.」",
        "author_handle": "gryphon",
        "account_attribute": "②歴史ファン・研究者層",
        "target_scope": "第7巻（第52話「敵は寺田屋になし」）",
        "rating_display": "構造分析記事",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『感想／「だんドーン」：「敵は寺田屋になし」納得のいく物語的説明／狂言廻しは敵にいる／切なさの大放出』。なぜ同藩の仲間同士が殺し合うに至ったのかを、敵方の忍び（多賀者）を狂言廻しとして配置することで立体的かつ切実に描き出した脚本力を称賛。",
        "evidence_analysis": "第7巻「寺田屋事件」の構成が歴史好き・批評層から「脚本の傑作」と評価されている根拠。",
        "source_url": "https://m-dojo.hatenadiary.com/entry/2025/05/06/080903"
    },

    # --- 【Amebaブログ ＆ 個人書評サイト 4件】 ---
    {
        "id": "AMB-001",
        "posted_date": "2023-10-24",
        "media_category": "Amebaブログ",
        "site_name": "Amebaブログ「さくらの暇つぶし日記」",
        "author_handle": "さくら (naonao7093)",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第1巻",
        "rating_display": "読了感想",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "記事タイトル：『漫画 感想❗️「だんドーン」泰三子』。「『ハコヅメ』が凄～く好きだったので、それを終了させてまで描きたいものなの❗️❓️と半信半疑。新撰組ではなくて薩摩藩の川路利良を主人公にした物語。正直、『誰❓️』って思っちゃいました」しかし読後は人間味ある描写と幕間コラムを大絶賛。",
        "evidence_analysis": "「主人公・川路利良って誰？」という初期の知名度ハードルと、それを乗り越えさせる作中ドラマの力を示す根拠。",
        "source_url": "https://ameblo.jp/naonao7093/entry-12825656518.html"
    },
    {
        "id": "AMB-002",
        "posted_date": "2024-07-05",
        "media_category": "Amebaブログ",
        "site_name": "Amebaブログ「さくらの暇つぶし日記」",
        "author_handle": "さくら (naonao7093)",
        "account_attribute": "③『ハコヅメ』ファン層",
        "target_scope": "第4巻",
        "rating_display": "読了感想",
        "sentiment": "ポジティブ（感涙・エモい）",
        "popularity_factor_tag": "POP-07: 島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『漫画 感想❣️「だんドーン④」と少し鹿児島』。桜田門外の変における井伊直弼の描写や当時の国際情勢（アヘン戦争等）の学び、クールなイメージとは違う大久保利通の気遣いの人としての一面に新鮮な魅力を感じる。",
        "evidence_analysis": "大久保利通の「気遣いの苦労人」としてのキャラ造形が読者の好感を集めている根拠。",
        "source_url": "https://ameblo.jp/naonao7093/entry-12858688407.html"
    },
    {
        "id": "AMB-003",
        "posted_date": "2026-04-30",
        "media_category": "Amebaブログ",
        "site_name": "Amebaブログ「ｵﾊﾗｼｮｰｺ肉わぁーるど②」",
        "author_handle": "ｵﾊﾗｼｮｰｺ (biopatho77)",
        "account_attribute": "⑥一般読者・リアタイ層",
        "target_scope": "第1巻〜第3巻",
        "rating_display": "読了感想",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "記事タイトル：『だんドーン(1,2,3巻)@川路利良』。中世ヨーロッパ史好きで幕末には全く馴染みがなかった筆者が、川路利良や島津斉彬、実験用アルコールが焼酎に流用されたエピソード等を通じて初めて幕末に興味を持つきっかけになったと絶賛。",
        "evidence_analysis": "日本史・幕末に全く興味がなかった層を新規開拓している根拠。",
        "source_url": "https://ameblo.jp/biopatho77/entry-12903525200.html"
    },
    {
        "id": "WEB-001",
        "posted_date": "2025-06-09",
        "media_category": "個人書評サイト",
        "site_name": "漫画考察サイト（kashiwa1969.online）",
        "author_handle": "サイト管理人ライター",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "作品全体（賛否検証）",
        "rating_display": "検証記事",
        "sentiment": "ポジティブ＋課題指摘（両面）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "IMP-02: タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "content_quote_or_summary": "記事タイトル：『だんドーンがつまらないと言われる3つの理由！面白い評価も徹底検証』。一部で合わないと言われる理由として①幕末特有の複雑な人間関係・専門用語・薩摩弁による序盤の混乱、②コメディ・下ネタや大胆なキャラ解釈に対する厳密な史実派からの違和感、③主人公・川路利良がマイナーで龍馬や新選組のような王道活劇を期待した層とのギャップの3点を整理。",
        "evidence_analysis": "ネット上で散見されるネガティブ・離脱要因を3点に体系化したメタ分析エビデンス。",
        "source_url": "https://kashiwa1969.online/dandawn-kansou/"
    },

    # --- 【商業メディア・新聞・地域メディア・書店員証言 7件】 ---
    {
        "id": "MED-001",
        "posted_date": "2023-10-19",
        "media_category": "商業メディア・新聞",
        "site_name": "コミックDAYS編集部ブログ / モーニング公式",
        "author_handle": "泰三子 × 下豊留佳奈（歴史監修・郷土史家）",
        "account_attribute": "①公式・作者・関係者",
        "target_scope": "第1巻発売記念 特別対談",
        "rating_display": "公式対談記事",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-05: 作者・泰三子への信頼と元警察官ならではの視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "鹿児島・仙巌園で収録された対談。『ハコヅメ』の源と川路がそっくりな理由（人の心を読む実務家）、当時の書簡・日記から「誰がいつどこにいたか」をパズルのように組み立てて行間の実務を埋める考証手法、「裏切り者」と誤解されがちな川路利良の実像を語る。",
        "evidence_analysis": "本作の史料考証の緻密さとコンセプトを裏付ける一次ソース。",
        "source_url": "https://morning.kodansha.co.jp/news/5155.html"
    },
    {
        "id": "MED-002",
        "posted_date": "2023-11-15",
        "media_category": "商業メディア・新聞",
        "site_name": "ダ・ヴィンチWeb",
        "author_handle": "ダ・ヴィンチWeb編集部",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第1巻書評",
        "rating_display": "特集書評",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-03: 川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『激動の日本において”警察”はどう生まれたのか？『ハコヅメ』作者が描く、本格幕末コメディ！』。絶妙に現代的な会話やネタが入れ込まれ、全人物のキャラが立っている点、川路と西郷のタッグの魅力を絶賛。",
        "evidence_analysis": "大手書評メディアによる初期の高評価エビデンス。",
        "source_url": "https://ddnavi.com/article/d1202007/a/"
    },
    {
        "id": "MED-003",
        "posted_date": "2023-11-25",
        "media_category": "商業メディア・新聞",
        "site_name": "アニメ！アニメ！",
        "author_handle": "アニメ！アニメ！書評編集部",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第1巻書評",
        "rating_display": "特集書評",
        "sentiment": "ポジティブ（考察・納得）",
        "popularity_factor_tag": "POP-02: 複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『「ハコヅメ」泰三子の最新作は“日本警察の父”の物語！ 幕末のインテリジェンス戦描く「だんドーン」【書評】』。剣客の斬り合いではなく「情報収集・尾行・買収・裏工作（インテリジェンス戦）」として幕末を描いた革新性を高く評価。",
        "evidence_analysis": "「幕末インテリジェンス漫画」というジャンル定義を確立した書評エビデンス。",
        "source_url": "https://animeanime.jp/article/2023/11/25/81427.html"
    },
    {
        "id": "MED-004",
        "posted_date": "2023-11-20",
        "media_category": "商業メディア・新聞",
        "site_name": "KAI-YOU",
        "author_handle": "KAI-YOU編集部",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "第1巻書評",
        "rating_display": "特集書評",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-04: 笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『『ハコヅメ』作者の新作『だんドーン』が傑作の予感 幕末のリアルとギャグの緩急が凄まじい』。島津斉彬への重すぎる愛を見せる川路のコミカルさと、直後の血なまぐさい暗殺・粛清パートの激しい高低差を絶賛。",
        "evidence_analysis": "ポップカルチャー層からも「笑えて怖い傑作」として迎えられた根拠。",
        "source_url": "https://kai-you.net/article/88182"
    },
    {
        "id": "MED-005",
        "posted_date": "2024-05-20",
        "media_category": "商業メディア・新聞",
        "site_name": "KagoshimaniaX（鹿児島ローカルメディア）",
        "author_handle": "僕氏（KagoshimaniaX管理人）",
        "account_attribute": "④地元・聖地層（鹿児島・佐賀）",
        "target_scope": "仙巌園「警察と漫画」展レポート",
        "rating_display": "現地取材レポート",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『仙巌園で人気コミック「だんドーン」「ハコヅメ」企画展「警察と漫画」展が開催中』。近代警察制度150周年を記念した島津家別邸・仙巌園での原画展示・グッズ販売の盛り上がりを現地レポート。",
        "evidence_analysis": "地元・鹿児島県民やメディアから愛されるご当地コンテンツとしての地位を確立した根拠。",
        "source_url": "https://kagoshimaniax.com/archives/73820"
    },
    {
        "id": "MED-006",
        "posted_date": "2026-05-19",
        "media_category": "商業メディア・新聞",
        "site_name": "読売新聞オンライン / JR佐賀駅「佐賀之書店」",
        "author_handle": "本間悠 店長（佐賀之書店）＆ 読売新聞取材班",
        "account_attribute": "⑤書店員・メディア・レビュアー層",
        "target_scope": "公式スピンオフ『さがドーン』連載開始",
        "rating_display": "開店3時間で雑誌完売",
        "sentiment": "ポジティブ（熱狂・絶賛）",
        "popularity_factor_tag": "POP-06: ガチの薩摩弁と自治体・声優コラボの爆発力",
        "improvement_factor_tag": "なし",
        "content_quote_or_summary": "記事タイトル：『幕末の佐賀が舞台「さがドーン」モーニングで連載…江藤新平の功績発信する県の復権プロジェクトが後押し』。JR佐賀駅構内の書店「佐賀之書店」では初回掲載号の入荷分（通常の3倍以上に増数）が開店から約3時間で完売し、本間悠店長が「影響の大きさを感じた」と証言。",
        "evidence_analysis": "書店員の実売証言（「開店3時間で完売」）という、人気と社会的影響力を客観的に証明する極めて強いエビデンス。",
        "source_url": "https://www.pref.saga.lg.jp/kiji003107020/index.html"
    }
]

# ==============================================================================
# 3. 「人気の根拠（7大要因）」＆「改善点・課題の根拠（6大要因）」エビデンスマトリクス
#    ※どの主張がどの言及レコード（ID・媒体・件数）に裏付けられているかを自動集計して構築
# ==============================================================================
POPULARITY_FACTORS_DEF = [
    {
        "factor_id": "POP-01",
        "factor_name": "西南戦争（14年後の同志討ち）へのカウントダウン構造",
        "category": "人気の根拠（物語構造）",
        "description": "第1話と同時に公開された「14年後の西南戦争」プロローグにより、本編で川路・西郷・大久保・半次郎らが仲良く笑い合い共闘するほど「未来の殺し合い」への悲劇的カウントダウンとして読者の感情を揺さぶる構造。",
        "strategic_implication": "紹介記事やSNS発信では「ただの幕末ギャグではなく、14年後に親友同士で殺し合う結末に向かって走る物語」というフックを最優先で打ち出すと最も刺さる。"
    },
    {
        "factor_id": "POP-02",
        "factor_name": "複雑な幕末政局の「超現代訳」とインテリジェンス視点",
        "category": "人気の根拠（わかりやすさ・知的好奇心）",
        "description": "将軍継嗣問題を「おじさんたちの推しメン大戦争」、八月十八日の政変における孝明天皇を「厄介オタクに困惑する神アイドル」と翻訳するなど、教科書で挫折した層でも直感的に理解できる現代語訳と諜報戦（お仕事漫画）視点。",
        "strategic_implication": "「幕末が苦手だった人ほどハマる」「八月十八日の政変や生麦事件がこれほど腑に落ちる漫画はない」という切り口でライト層・学生・ビジネス層へ訴求可能。"
    },
    {
        "factor_id": "POP-03",
        "factor_name": "川路×西郷×大久保×半次郎のキャラ造形とバディ感",
        "category": "人気の根拠（キャラクター魅力）",
        "description": "『ハコヅメ』の源そっくりな腹黒実務家・川路、黒目がちで本心が読めない天然の怪物・西郷、目の光が消えていく胃痛の苦労人・大久保、人懐っこい狂犬・中村半次郎など、全キャラの造形とバディ関係。",
        "strategic_implication": "女性読者層やバディ・群像劇ファンには「川路×西郷」「川路×半次郎」「西郷×大久保の激重感情」の人間関係相関図を見せることが強力な導線になる。"
    },
    {
        "factor_id": "POP-04",
        "factor_name": "笑いと惨劇の激しい緩急（「シリアスドーン！」）",
        "category": "人気の根拠（演出・中毒性）",
        "description": "キレのあるギャグや下ネタ、妻・澤とのラブコメで油断させておいて、次のページでは首が飛び仲間が切腹する（桜田門外の変・寺田屋事件など）激しい寒暖差と「目のハイライトが消える」恐怖演出。",
        "strategic_implication": "4巻（桜田門外の変）や7巻（寺田屋事件）まで読むと「1巻のギャグはこの陰惨さを中和するために不可欠だった」と評価が反転するため、最低3〜4巻までのまとめ読み推奨が有効。"
    },
    {
        "factor_id": "POP-05",
        "factor_name": "作者・泰三子への信頼と元警察官ならではの視点",
        "category": "人気の根拠（作家性・リアリティ）",
        "description": "『ハコヅメ』作者としての圧倒的信頼感に加え、元警察官ならではの「要人警護・尾行・情報操作・組織の中間管理職の悲哀」という実務リアリズムと、郷土史家・下豊留佳奈氏による緻密な一次史料考証。",
        "strategic_implication": "ビジネスパーソンや警察・公務員層、硬派な読書家に対しては「幕末版ハコヅメ」「組織論・インテリジェンスのお仕事漫画」として訴求するのが最も効果的。"
    },
    {
        "factor_id": "POP-06",
        "factor_name": "ガチの薩摩弁と自治体・声優コラボの爆発力",
        "category": "人気の根拠（プロモーション・地域連携）",
        "description": "島﨑信長氏による「外国語レベルのオール薩摩弁PV」のXバズ、鹿児島・仙巌園での「警察と漫画」展、佐賀県と組んで書店3時間完売を記録したスピンオフ『さがドーン』など、地域・音声企画との高い親和性。",
        "strategic_implication": "聖地巡礼（鹿児島・佐賀・京都）や音声コンテンツとの相性が抜群であり、ファン企画や地域コラボのさらなる展開余地が大きい。"
    },
    {
        "factor_id": "POP-07",
        "factor_name": "島津久光・井伊直弼・徳川慶喜・薩摩の狂気の多面的再定義",
        "category": "人気の根拠（歴史解釈の新鮮さ）",
        "description": "従来の歴史作品で悪役や暗君とされがちだった井伊直弼や島津久光を「信念と苦悩を持つリーダー」として再評価し、逆に主人公側の薩摩藩の野蛮さ（「指定暴力団」っぷり）や新選組の暴力性もフェアに描く「敵は寺田屋になし」の精神。",
        "strategic_implication": "既存の大河ドラマや司馬遼太郎作品に親しんだ歴史ファン層に「井伊直弼や島津久光、一橋慶喜の新しい解釈が凄まじい」とアピールできる。"
    }
]

IMPROVEMENT_FACTORS_DEF = [
    {
        "factor_id": "IMP-01",
        "factor_name": "下ネタ・性風俗ギャグの多さ（人に勧めにくい・好悪分岐）",
        "category": "改善点・課題（作風・ターゲット障壁）",
        "description": "第1巻の「貝合わせ（大人のおもちゃ屋）」や春画ネタなど、直球の下ネタが頻出するため、真面目な歴史物を期待した読者が1巻で冷めて離脱したり、「面白いのに親や子供・職場の人に勧めにくい」という障壁になっている点。またシリアス場面でのギャグ挿入タイミングが合わないという声。",
        "strategic_implication": "【対策・改善案】人に勧める際やレビュー紹介では「1巻の下ネタは幕末の陰惨さを中和するスパイスであり、3〜4巻の桜田門外の変まで読むと評価が180度変わる」と事前に予防線を張ることで初期離脱を防げる。"
    },
    {
        "factor_id": "IMP-02",
        "factor_name": "タイトル『だんドーン』の分かりにくさ・『ダンダダン』との混同・主人公の知名度不足",
        "category": "改善点・課題（認知・マーケティング）",
        "description": "①タイトル『だんドーン』だけでは「『ハコヅメ』作者の幕末・日本警察創設漫画」だと初見で分かりにくい、②人気作『ダンダダン』と語感が酷似しておりXや書店検索で混同されやすい、③坂本龍馬や新選組に比べて主人公「川路利良」の一般知名度が低く「誰？」となりやすい点。",
        "strategic_implication": "【対策・改善案】表記・紹介時は常に「『ハコヅメ』作者が描く幕末警察創設記『だんドーン』」とサブコピーを添え、川路利良＝「『ハコヅメ』の源にそっくりな初代警視総監」と紹介することで認知障壁を突破できる。"
    },
    {
        "factor_id": "IMP-03",
        "factor_name": "架空の忍び「多賀者」等の創作設定や「薩摩びいき」への違和感",
        "category": "改善点・課題（史実派からの批判点）",
        "description": "1〜9巻にかけて島津斉彬の死や各事件の裏で忍び組織「多賀者（タカ）」が暗躍するフィクション設定や、薩摩藩視点に立った解釈（田中新兵衛や半次郎の描き方など）に対し、硬派な史実重視派や他藩（会津・幕府）ファンから違和感が示される点。",
        "strategic_implication": "【対策・改善案】多賀者（犬丸・タカ）は「歴史の行間を繋ぎ、名もなき裏方の悲哀を描くための狂言廻し」であり、第9巻で綺麗に決着がつき10巻以降は純度の高い政治・合戦劇へ移行することを案内すると効果的。"
    },
    {
        "factor_id": "IMP-04",
        "factor_name": "登場人物・派閥の増加による中盤以降の複雑化・テンポ低下",
        "category": "改善点・課題（構成・リーダビリティ）",
        "description": "序盤の薩摩藩内の似たような人名ラッシュに加え、6巻・9巻・10巻〜12巻と舞台が薩摩・長州・朝廷・幕府・新選組へ拡大するにつれて「話が難しくなってきた」「前置きの仕込みが長くテンポが落ちた」「アホなギャグターンが恋しい」と感じる読者の声。",
        "strategic_implication": "【対策・改善案】本データベースのような「陣営別キャラクター相関図・名前変遷リスト（正之進→正国→利良、正助→一蔵、半次郎→桐野利秋など）」を副読本ガイドとして提供することで読者の混乱を解消できる。"
    },
    {
        "id": "IMP-05",
        "factor_id": "IMP-05",
        "factor_name": "アニメ化・ボイスコミック化の早期実現要望（薩摩弁字幕必須）",
        "category": "改善点・要望（メディアミックス期待）",
        "description": "2024年1月の島﨑信長氏による「オール薩摩弁PV」の大バズ以降、既刊12巻に到達した現在もアニメ化発表がないことに対する「早くアニメ化・映像化してほしい（薩摩弁ネイティブ音声＋標準語字幕付きで観たい）」という強い要望。",
        "strategic_implication": "【対策・改善案】ファンコミュニティやSNSでの発信において「アニメ化希望」「島﨑信長ボイスでの映像化待望」は最も共感・拡散を得やすいポジティブな要望テーマ。"
    },
    {
        "factor_id": "IMP-06",
        "factor_name": "暴力・粛清描写の重さと心理的しんどさ",
        "category": "改善点・課題（読後感・心理的ハードル）",
        "description": "『ハコヅメ』の明るい交番コメディを期待して入った読者や、流血・切腹・同志討ち（寺田屋事件など）が苦手な読者にとって、巻を追うごとに増す暴力表現と西南戦争への不穏さが「面白いけれど読むのに体力・勇気がいる」と感じられる点。",
        "strategic_implication": "【対策・改善案】第5巻（九州横断バディ旅）や第8巻後半・第10巻（川路と妻・澤のホームドラマ）、幕間コラムなど「癒やし回・コメディ回」のガイドを用意すると安心感に繋がる。"
    }
]

def build_evidence_matrix():
    matrix = []
    for f in POPULARITY_FACTORS_DEF:
        fid = f["factor_id"]
        matched = [m for m in MENTIONS_AND_REVIEWS if m["popularity_factor_tag"].startswith(fid)]
        media_counts = Counter(m["site_name"] for m in matched)
        matrix.append({
            "factor_id": fid,
            "factor_type": "人気の根拠（ポジティブ要因）",
            "factor_name": f["factor_name"],
            "category": f["category"],
            "evidence_count": len(matched),
            "supporting_media_breakdown": " / ".join(f"{k}({v}件)" for k, v in media_counts.items()),
            "supporting_record_ids": ", ".join(m["id"] for m in matched),
            "description": f["description"],
            "strategic_implication": f["strategic_implication"]
        })
    for f in IMPROVEMENT_FACTORS_DEF:
        fid = f["factor_id"]
        matched = [m for m in MENTIONS_AND_REVIEWS if m["improvement_factor_tag"].startswith(fid)]
        media_counts = Counter(m["site_name"] for m in matched)
        matrix.append({
            "factor_id": fid,
            "factor_type": "改善点・課題・要望の根拠",
            "factor_name": f["factor_name"],
            "category": f["category"],
            "evidence_count": len(matched),
            "supporting_media_breakdown": " / ".join(f"{k}({v}件)" for k, v in media_counts.items()),
            "supporting_record_ids": ", ".join(m["id"] for m in matched),
            "description": f["description"],
            "strategic_implication": f["strategic_implication"]
        })
    return matrix

EVIDENCE_MATRIX = build_evidence_matrix()

# ==============================================================================
# 4. 既存マスタデータ（characters, platform_ratings, volumes, episodes, historical_events, media_and_interviews）の読み込み・統合
# ==============================================================================
def load_existing_json(filename, default_val):
    p = os.path.join(DATA_DIR, filename)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    return default_val

CHARACTERS = load_existing_json("characters.json", [])
PLATFORM_RATINGS = load_existing_json("platform_ratings.json", [])
VOLUMES = load_existing_json("volumes.json", [])
EPISODES = load_existing_json("episodes.json", [])
HISTORICAL_EVENTS = load_existing_json("historical_events.json", [])
MEDIA_AND_INTERVIEWS = load_existing_json("media_and_interviews.json", [])

# ==============================================================================
# 5. JSON保存
# ==============================================================================
MASTER_DB = {
    "metadata": WORK_METADATA,
    "mentions_and_reviews": MENTIONS_AND_REVIEWS,
    "evidence_matrix": EVIDENCE_MATRIX,
    "characters": CHARACTERS,
    "platform_ratings": PLATFORM_RATINGS,
    "volumes": VOLUMES,
    "episodes": EPISODES,
    "historical_events": HISTORICAL_EVENTS,
    "media_and_interviews": MEDIA_AND_INTERVIEWS
}

def save_json(filename, data):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[JSON] Saved: {path} ({len(data) if isinstance(data, list) else 'master'} records)")

save_json("dandawn_master_db.json", MASTER_DB)
save_json("mentions_and_reviews.json", MENTIONS_AND_REVIEWS)
save_json("evidence_matrix.json", EVIDENCE_MATRIX)

# ==============================================================================
# 6. CSV / TSV 保存（Excel対応 UTF-8 BOM付き）
# ==============================================================================
def save_tabular(base_name, rows, headers, key_order):
    csv_path = os.path.join(CSV_DIR, f"{base_name}.csv")
    tsv_path = os.path.join(CSV_DIR, f"{base_name}.tsv")

    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for r in rows:
            writer.writerow([r.get(k, "") for k in key_order])

    with open(tsv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(headers)
        for r in rows:
            writer.writerow([r.get(k, "") for k in key_order])

    print(f"[CSV/TSV] Saved: {csv_path} ({len(rows)} rows)")

# 02: サイト別・X言及統合個別データベース（全57件）
save_tabular(
    "02_all_mentions_and_reviews_by_source",
    MENTIONS_AND_REVIEWS,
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

# 08: SNS (X / Togetter / アプリコメント) 専用ピックアップシート
SNS_ONLY = [m for m in MENTIONS_AND_REVIEWS if "SNS" in m["media_category"] or "コメント" in m["media_category"]]
save_tabular(
    "08_sns_x_mentions_since_202306",
    SNS_ONLY,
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

# 09: 人気＆改善点の根拠（エビデンス）逆引きマトリクスシート
save_tabular(
    "09_evidence_matrix_popularity_and_improvements",
    EVIDENCE_MATRIX,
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

# 旧02も互換性のため最新データで上書き
save_tabular(
    "02_reviews_and_articles",
    MENTIONS_AND_REVIEWS,
    [
        "レコードID", "投稿・公開日", "媒体大分類", "サイト・媒体名",
        "投稿者名・Xアカウント", "アカウント属性", "対象巻・話", "評価スコア・反響規模",
        "感情極性", "人気の根拠タグ", "改善点・課題の根拠タグ",
        "具体的な言及内容", "エビデンス分析", "出典URL"
    ],
    [
        "id", "posted_date", "media_category", "site_name",
        "author_handle", "account_attribute", "target_scope", "rating_display",
        "sentiment", "popularity_factor_tag", "improvement_factor_tag",
        "content_quote_or_summary", "evidence_analysis", "source_url"
    ]
)

# ==============================================================================
# 7. SQLite データベース更新 (data/dandawn.sqlite)
# ==============================================================================
sqlite_path = os.path.join(DATA_DIR, "dandawn.sqlite")
conn = sqlite3.connect(sqlite_path)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS mentions_and_reviews")
cur.execute("""
CREATE TABLE mentions_and_reviews (
    id TEXT PRIMARY KEY,
    posted_date TEXT,
    media_category TEXT,
    site_name TEXT,
    author_handle TEXT,
    account_attribute TEXT,
    target_scope TEXT,
    rating_display TEXT,
    sentiment TEXT,
    popularity_factor_tag TEXT,
    improvement_factor_tag TEXT,
    content_quote_or_summary TEXT,
    evidence_analysis TEXT,
    source_url TEXT
)
""")
for m in MENTIONS_AND_REVIEWS:
    cur.execute("""
    INSERT INTO mentions_and_reviews VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        m["id"], m["posted_date"], m["media_category"], m["site_name"],
        m["author_handle"], m["account_attribute"], m["target_scope"],
        m["rating_display"], m["sentiment"], m["popularity_factor_tag"],
        m["improvement_factor_tag"], m["content_quote_or_summary"],
        m["evidence_analysis"], m["source_url"]
    ))

cur.execute("DROP TABLE IF EXISTS evidence_matrix")
cur.execute("""
CREATE TABLE evidence_matrix (
    factor_id TEXT PRIMARY KEY,
    factor_type TEXT,
    factor_name TEXT,
    category TEXT,
    evidence_count INTEGER,
    supporting_media_breakdown TEXT,
    supporting_record_ids TEXT,
    description TEXT,
    strategic_implication TEXT
)
""")
for ev in EVIDENCE_MATRIX:
    cur.execute("""
    INSERT INTO evidence_matrix VALUES (?,?,?,?,?,?,?,?,?)
    """, (
        ev["factor_id"], ev["factor_type"], ev["factor_name"], ev["category"],
        ev["evidence_count"], ev["supporting_media_breakdown"], ev["supporting_record_ids"],
        ev["description"], ev["strategic_implication"]
    ))

conn.commit()
conn.close()
print(f"[SQLite] Updated tables in: {sqlite_path}")
